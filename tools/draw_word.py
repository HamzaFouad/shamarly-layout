#!/usr/bin/env python3
"""Hides or colours words on a page picture, with nothing but data/word-positions.json.

    python3 tools/draw_word.py PAGE PICTURE OUT.png hide  2:6:3 2:7:1
    python3 tools/draw_word.py PAGE PICTURE OUT.png colour 2:6:3
    python3 tools/draw_word.py PAGE PICTURE OUT.png boxes

You bring the page picture yourself: a whole page of the classic Haddad print, cut like the
pictures of Quran for Android. This project holds no picture of the print. Needs Python 3.9 and Pillow.
"""
import json
import os
import sys

try:
    from PIL import Image, ImageChops, ImageDraw
except ImportError:
    raise SystemExit("This one tool needs Pillow: pip install pillow")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIG = 2  # masks are made at twice the size, so that their edges fall where the file says


def load(page, root=ROOT):
    with open(os.path.join(root, "data", "word-positions.json"), encoding="utf-8") as f:
        return json.load(f)["pages"][page - 1]["lines"]


def box(line, size):
    """left, right, top, bottom of a line in points of the picture"""
    w, h = size
    return line["left"] * w, line["right"] * w, line["top"] * h, (line["top"] + line["height"]) * h


def path(points, line, size):
    x0, x1, y0, y1 = box(line, size)
    return [(x1 - x * (x1 - x0), y0 + y * (y1 - y0)) for x, y in points]


def fill(points, size):
    m = Image.new("L", (size[0] * BIG, size[1] * BIG), 0)
    ImageDraw.Draw(m).polygon([(x * BIG, y * BIG) for x, y in points], fill=255)
    return m


def mask(lines, number, i, size):
    """where word i (0 is the rightmost) of a line stands: a picture, white is the word"""
    k = next(k for k, x in enumerate(lines) if x["line"] == number)
    line = lines[k]
    x0, x1, y0, y1 = box(line, size)

    def border(j):
        if j < 0:
            return [(x1 + 1, y0), (x1 + 1, y1)]
        if j >= len(line["borders"]):
            return [(x0 - 1, y0), (x0 - 1, y1)]
        b = line["borders"][j]
        return path(b if isinstance(b, list) else [[b, 0], [b, 1]], line, size)

    def left_of(b):
        return fill([(-5, y0), (b[0][0], y0)] + b + [(b[-1][0], y1), (-5, y1)], size)

    m = ImageChops.subtract(left_of(border(i - 1)), left_of(border(i)))
    for other in ([k - 1] if k else []) + [k]:
        if "below" in lines[other]:
            t = path(lines[other]["below"], lines[other], size)
            above = fill([(-5, 0), (-5, t[0][1])] + t + [(size[0] + 5, t[-1][1]), (size[0] + 5, 0)], size)
            m = ImageChops.multiply(m, above) if other == k else ImageChops.subtract(m, above)
    return m.resize(size, Image.BOX).point(lambda v: 255 if v > 127 else 0)


def find(lines, word):
    for x in lines:
        for i, w in enumerate(x.get("words", [])):
            if w["id"] == word:
                return x["line"], i
    raise SystemExit(f"{word} is not on this page")


def draw(page, picture, how, words, root=ROOT, colour=(205, 25, 25), paper=(255, 255, 255)):
    """the picture with the words hidden ("hide"), coloured ("colour"), or with all boxes ("boxes")"""
    lines, picture = load(page, root), picture.convert("RGBA")
    im = Image.new("RGB", picture.size, paper)  # the page images have no background of their own
    im.paste(picture, mask=picture.getchannel("A"))
    for word in words:
        m = mask(lines, *find(lines, word), im.size)
        if how == "hide":
            im.paste(paper, mask=m)
        else:  # the ink takes the colour, the paper stays as it is
            ink = ImageChops.multiply(ImageChops.invert(im.convert("L")), m)
            im.paste(colour, mask=ink)
    if how == "boxes":
        d = ImageDraw.Draw(im)
        for x in lines:
            x0, x1, y0, y1 = box(x, im.size)
            d.rectangle((x0, y0, x1, y1), outline=(150, 150, 150))
            for b in x.get("borders", []):
                d.line(path(b if isinstance(b, list) else [[b, 0], [b, 1]], x, im.size), fill=(0, 90, 220), width=2)
            if "below" in x:
                d.line(path(x["below"], x, im.size), fill=(0, 150, 60), width=2)
    return im


if __name__ == "__main__":
    if len(sys.argv) < 5 or sys.argv[4] not in ("hide", "colour", "boxes"):
        raise SystemExit(__doc__)
    draw(int(sys.argv[1]), Image.open(sys.argv[2]), sys.argv[4], sys.argv[5:]).save(sys.argv[3])
