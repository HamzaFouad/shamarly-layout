"""Run from the main folder: python3 -m unittest discover -s tests"""
import copy
import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_words  # noqa: E402


class WordPositions(unittest.TestCase):
    """The file must be good, and the checker must see each planted fault."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "data", "word-positions.json"), encoding="utf-8") as f:
            cls.good = json.load(f)

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        shutil.copytree(os.path.join(ROOT, "source"), os.path.join(self.root, "source"))
        os.mkdir(os.path.join(self.root, "data"))
        self.d = copy.deepcopy(self.good)
        self.line = next(x for x in self.d["pages"][2]["lines"] if x["line"] == 2)

    def faults(self):
        with open(os.path.join(self.root, "data", "word-positions.json"), "w", encoding="utf-8") as f:
            json.dump(self.d, f)
        return check_words.check(self.root)[0]

    def sees(self, says):
        faults = self.faults()
        self.assertTrue(any(says in x for x in faults), faults[:5])

    def test_no_fault(self):
        self.assertEqual(self.faults(), [])

    def test_no_quran_text(self):
        """Only the head of the file may hold letters; the words are named by number."""
        text = json.dumps(self.good["pages"], ensure_ascii=False)
        self.assertFalse(any("\u0600" <= c <= "\u06ff" for c in text))

    def test_lost_word(self):
        del self.line["words"][3]
        self.sees("all of them, in order")

    def test_two_words_changed_over(self):
        w = self.line["words"]
        w[2]["start"], w[3]["start"] = w[3]["start"], w[2]["start"]
        self.sees("must stand left of")

    def test_width_too_big(self):
        self.line["words"][4]["width"] = 1.2
        self.sees("start or width is wrong")

    def test_lost_border(self):
        self.line["borders"].pop()
        self.sees("one border between two words")

    def test_borders_in_wrong_order(self):
        self.line["borders"].reverse()
        self.sees("from right to left")

    def test_lost_line(self):
        self.d["pages"][99]["lines"].pop()
        self.sees("is missing")

    def test_part_of_a_basmala_left_out(self):
        line = next(x for x in self.d["pages"][482]["lines"] if x["kind"] == "basmala")
        line["right"] = 0.59215
        self.sees("too narrow")

    def test_box_upside_down(self):
        self.line["left"], self.line["right"] = self.line["right"], self.line["left"]
        self.sees("the box is wrong")


if __name__ == "__main__":
    unittest.main()
