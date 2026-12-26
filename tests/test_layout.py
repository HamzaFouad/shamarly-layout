"""Run from the main folder: python3 -m unittest discover -s tests"""
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build  # noqa: E402
import check  # noqa: E402


class GoodFiles(unittest.TestCase):
    def test_no_fault(self):
        self.assertEqual(check.check()[0], [])

    def test_same_bytes_on_every_run(self):
        """In an empty folder, so that nothing old is kept."""
        with tempfile.TemporaryDirectory() as root:
            shutil.copytree(os.path.join(ROOT, "source"), os.path.join(root, "source"))
            self.assertEqual(build.build(root), build.build(root))

    def test_data_is_what_source_gives(self):
        for name, data in build.build().items():
            with self.subTest(name), open(os.path.join(ROOT, "data", name), "rb") as f:
                self.assertEqual(f.read(), data)


class PlantedFaults(unittest.TestCase):
    """Each test spoils a copy. The checker must see it without help from SHA256SUMS."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        for folder in ("source", "data"):
            shutil.copytree(os.path.join(ROOT, folder), os.path.join(self.root, folder))

    def faults(self, sums=False):
        return check.check(self.root, sums)[0]

    def swap(self, name, old, new):
        path = os.path.join(self.root, *name.split("/"))
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        self.assertEqual(text.count(old), 1, "the place to spoil must be there once")
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text.replace(old, new))

    def spoil_source(self, old, new, says):
        self.swap("source/layout.tsv", old, new)
        faults = self.faults()
        self.assertTrue(any(says in x for x in faults), faults[:5])

    def test_the_copy_is_good(self):
        self.assertEqual(self.faults(True), [])

    def test_lost_word(self):
        self.spoil_source("\n3\t2\ttext\t\t0\t2:6:1\t2:6:9\n", "\n3\t2\ttext\t\t0\t2:6:1\t2:6:8\n", "must come next")

    def test_doubled_word(self):
        self.spoil_source("\n3\t3\ttext\t\t0\t2:6:10\t", "\n3\t3\ttext\t\t0\t2:6:9\t", "must come next")

    def test_lost_ayah_end(self):
        self.spoil_source("\t2:5:1\t2:5:E\n", "\t2:5:1\t2:5:8\n", "must come next")

    def test_lost_quarter_sign(self):
        self.spoil_source("\t19:59:R\t", "\t19:59:1\t", "must come next")

    def test_word_that_does_not_exist(self):
        self.spoil_source("\t2:6:1\t2:6:9\n", "\t2:6:1\t2:6:99\n", "is not reached")

    def test_lost_line(self):
        self.spoil_source("\n3\t2\ttext\t\t0\t2:6:1\t2:6:9\n", "\n", "page 3: the lines are")

    def test_line_number_twice(self):
        self.spoil_source("\n3\t3\ttext\t", "\n3\t2\ttext\t", "page 3 line 2: out of order")

    def test_page_too_many(self):
        self.spoil_source("\n521\t15\ttext\t", "\n522\t15\ttext\t", "the pages are not 1 to 521")

    def test_wrong_surah_header(self):
        self.spoil_source("\n521\t5\theader\t113\t", "\n521\t5\theader\t112\t", "header of surah 112")

    def test_lost_basmala(self):
        self.spoil_source("\n521\t7\tbasmala\t113\t1\t\t\n", "\n", "112 basmalas")

    def test_wrong_word_count(self):
        self.swap("source/ayah-words.tsv", "\n2\t6\t11\t0\n", "\n2\t6\t12\t0\n")
        self.assertTrue(self.faults())

    def test_lost_ayah(self):
        self.swap("source/ayah-words.tsv", "\n2\t6\t11\t0\n", "\n")
        self.assertTrue(any("6,236" in x for x in self.faults()))

    def test_csv_differs(self):
        self.swap("data/shamarly-items.csv", "word,2,6,9,2:6:9\n", "word,2,6,8,2:6:8\n")
        self.assertTrue(any("items.csv" in x for x in self.faults()))

    def test_status_removed(self):
        self.swap("data/shamarly-layout.json", '"status": "pre-release"', '"status": "approved"')
        self.assertTrue(any("status" in x for x in self.faults()))

    def test_json_differs(self):
        self.swap("data/shamarly-layout.json", '"2:6:8","2:6:9"]', '"2:6:9","2:6:8"]')
        self.assertTrue(any("layout.json" in x for x in self.faults()))

    def test_sqlite_differs(self):
        db = sqlite3.connect(os.path.join(self.root, "data", "shamarly-layout.sqlite"))
        with db:
            db.execute("UPDATE lines SET last = '2:6:8' WHERE page = 3 AND line = 2")
        db.close()
        self.assertTrue(any("table lines" in x for x in self.faults()))

    def test_missing_file(self):
        os.remove(os.path.join(self.root, "data", "shamarly-layout.sqlite"))
        self.assertTrue(any("missing" in x for x in self.faults()))

    def test_moved_line_break_needs_the_fingerprints(self):
        """A break moved on both lines is still whole and in order. Only SHA256SUMS, or a person, can see it."""
        self.swap("source/layout.tsv", "\t2:6:1\t2:6:9\n", "\t2:6:1\t2:6:8\n")
        self.swap("source/layout.tsv", "\t2:6:10\t2:7:7\n", "\t2:6:9\t2:7:7\n")
        for name, data in build.build(self.root).items():
            if name != "SHA256SUMS":
                with open(os.path.join(self.root, "data", name), "wb") as f:
                    f.write(data)
        self.assertEqual(self.faults(), [])
        self.assertTrue(any("source/layout.tsv" in x for x in self.faults(True)))


if __name__ == "__main__":
    unittest.main()
