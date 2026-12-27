#!/usr/bin/env python3
"""Fetches the page images that data/word-positions.json was measured on, and checks each one.

    python3 tools/get_pages.py                     download all 521 pages into pages/ (about 120 MB)
    python3 tools/get_pages.py --zip FILE          take them from a zip you already have
    python3 tools/get_pages.py --check FOLDER      only check pages you already have
    python3 tools/get_pages.py --to FOLDER         put them in another folder

The word places fit only these exact images. So every page is compared with its fingerprint
(SHA-256) in source/page-images.sha256, and a page that is not the same is refused.

The images are not part of this project and not under its licence. They come from the server of
Quran for Android. We found no licence for them. Ask for permission before you publish them.
Needs only Python 3.9 or newer.
"""
import argparse
import hashlib
import os
import sys
import tempfile
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "https://files.quran.app/hafs/shemerly/zips/images_1200.zip"
INSIDE = "width_1200/"


def fingerprints(root=ROOT):
    """page001.png -> its SHA-256"""
    with open(os.path.join(root, "source", "page-images.sha256"), encoding="utf-8") as f:
        return {name: value for value, name in (x.split() for x in f)}


def check(folder, want):
    """what is wrong with the pages in this folder"""
    bad = []
    for name, value in want.items():
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            bad.append(f"{name} is missing")
            continue
        with open(path, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != value:
                bad.append(f"{name} is not the image we measured")
    return bad


def unpack(file, folder, want):
    """writes the pages that are the same as ours, and says what is wrong with the others"""
    bad = []
    os.makedirs(folder, exist_ok=True)
    with zipfile.ZipFile(file) as z:
        there = {x.filename: x for x in z.infolist()}
        for name, value in want.items():
            x = there.get(INSIDE + name)
            if x is None:
                bad.append(f"{name} is missing")
                continue
            if x.file_size > 20_000_000:
                bad.append(f"{name} is too big")
                continue
            data = z.read(x)
            if hashlib.sha256(data).hexdigest() != value:
                bad.append(f"{name} is not the image we measured")
                continue
            with open(os.path.join(folder, name), "wb") as f:
                f.write(data)
    return bad


def download(url, out):
    with urllib.request.urlopen(url, timeout=60) as r:
        size, done, shown = int(r.headers.get("Content-Length") or 0), 0, -1
        while True:
            part = r.read(1 << 20)
            if not part:
                break
            out.write(part)
            done += len(part)
            if size and done * 10 // size > shown:
                shown = done * 10 // size
                print(f"{shown * 10}%", flush=True)
    if size and done != size:
        raise OSError("the download stopped too early")
    out.seek(0)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--zip", metavar="FILE")
    a.add_argument("--check", metavar="FOLDER")
    a.add_argument("--to", metavar="FOLDER", default=os.path.join(ROOT, "pages"))
    a.add_argument("--url", default=URL, help=argparse.SUPPRESS)
    a = a.parse_args(argv)
    want = fingerprints()
    try:
        if a.check:
            bad = check(a.check, want)
        elif a.zip:
            bad = unpack(a.zip, a.to, want)
        else:
            print(f"Downloading from {a.url}")
            with tempfile.TemporaryFile() as f:
                download(a.url, f)
                bad = unpack(f, a.to, want)
    except (OSError, zipfile.BadZipFile) as e:
        print(f"It did not work: {e}")
        return 1
    for x in bad[:20]:
        print("FAULT", x)
    if bad:
        print(f"{len(bad)} of {len(want)} pages are wrong or missing. Do not use the word places with them.")
        return 1
    print(f"good: all {len(want)} pages are exactly the images we measured, in {a.check or a.to}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
