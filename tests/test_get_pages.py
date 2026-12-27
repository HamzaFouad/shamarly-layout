"""Run from the main folder: python3 -m unittest discover -s tests

No real page is needed: small made-up files stand in for the pages.
"""
import hashlib
import os
import re
import shutil
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import get_pages  # noqa: E402


class GetPages(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)
        self.pages = {"page001.png": b"one", "page002.png": b"two"}
        self.want = {k: hashlib.sha256(v).hexdigest() for k, v in self.pages.items()}
        self.out = os.path.join(self.dir, "pages")

    def zip(self, pages):
        path = os.path.join(self.dir, "a.zip")
        with zipfile.ZipFile(path, "w") as z:
            for k, v in pages.items():
                z.writestr("width_1200/" + k, v)
        return path

    def test_list_names_every_page_once(self):
        got = get_pages.fingerprints()
        self.assertEqual(sorted(got), ["page%03d.png" % p for p in range(1, 522)])
        self.assertTrue(all(re.fullmatch("[0-9a-f]{64}", x) for x in got.values()))

    def test_same_pages(self):
        self.assertEqual(get_pages.unpack(self.zip(self.pages), self.out, self.want), [])
        self.assertEqual(get_pages.check(self.out, self.want), [])

    def test_other_image_is_refused(self):
        self.pages["page002.png"] = b"another scan"
        bad = get_pages.unpack(self.zip(self.pages), self.out, self.want)
        self.assertEqual(bad, ["page002.png is not the image we measured"])
        self.assertFalse(os.path.exists(os.path.join(self.out, "page002.png")))

    def test_lost_page(self):
        del self.pages["page001.png"]
        self.assertEqual(get_pages.unpack(self.zip(self.pages), self.out, self.want), ["page001.png is missing"])

    def test_page_changed_later(self):
        get_pages.unpack(self.zip(self.pages), self.out, self.want)
        with open(os.path.join(self.out, "page001.png"), "ab") as f:
            f.write(b"x")
        self.assertEqual(get_pages.check(self.out, self.want), ["page001.png is not the image we measured"])


if __name__ == "__main__":
    unittest.main()
