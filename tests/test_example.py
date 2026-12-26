"""The page drawing, without any Quran text: made-up words stand in for it."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "examples", "draw_page.py")


class DrawPage(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = os.path.join(folder.name, "page.html")
        self.text = os.path.join(folder.name, "text.txt")

    def run_it(self, *args):
        r = subprocess.run([sys.executable, SCRIPT, *args, "--out", self.out], capture_output=True, text=True)
        page = ""
        if r.returncode == 0:
            with open(self.out, encoding="utf-8") as f:
                page = f.read()
        return r, page

    def made_up_text(self, drop=None):
        """Each word is its own name. As in Tanzil's file, four words stand before most surahs."""
        with open(os.path.join(ROOT, "source", "ayah-words.tsv"), encoding="utf-8") as f, open(self.text, "w", encoding="utf-8") as out:
            for row in f:
                if row.startswith("#") or not row.strip():
                    continue
                surah, ayah, words, rub = map(int, row.split("\t"))
                w = ["x"] * 4 if ayah == 1 and surah not in (1, 9) else []
                w += ["\u06de"] * rub + [f"w{surah}:{ayah}:{i}" for i in range(1, words + 1)]
                out.write(f"{surah}|{ayah}|{' '.join(w[:-1] if (surah, ayah) == drop else w)}\n")

    def items(self, page):
        with open(os.path.join(ROOT, "data", "shamarly-layout.json"), encoding="utf-8") as f:
            return [i for line in json.load(f)["pages"][page - 1]["lines"] for i in line.get("items", [])]

    def test_layout_alone_shows_every_word_in_order(self):
        _, page = self.run_it("3")
        at = [page.index(f">{i}<") for i in self.items(3) if i[-1] not in "ER"]
        self.assertEqual(at, sorted(at))
        self.assertGreater(len(at), 100)

    def test_every_page_with_a_text(self):
        self.made_up_text()
        r, page = self.run_it(*map(str, range(1, 522)), "--text", self.text)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(page.count(">w"), 77433 + 112)  # 112 basmala lines, each one piece

    def test_hidden_from_an_ayah_on(self):
        self.made_up_text()
        _, page = self.run_it("3", "--text", self.text, "--hide", "2:11")
        for i in self.items(3):
            if i[-1] not in "ER":
                hidden = int(i.split(":")[1]) >= 11
                self.assertIn(f'<span class="w{" no" if hidden else ""}">w{i}</span>', page)

    def test_a_text_with_other_counts_is_refused(self):
        self.made_up_text(drop=(2, 255))
        r, _ = self.run_it("3", "--text", self.text)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("2:255", r.stderr)

    def test_a_page_that_is_not_there(self):
        self.assertNotEqual(self.run_it("522")[0].returncode, 0)


if __name__ == "__main__":
    unittest.main()
