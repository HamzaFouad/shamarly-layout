#!/usr/bin/env python3
"""Draws pages of the layout as one HTML file.

    python3 examples/draw_page.py 3                                   the layout alone, words as numbers
    python3 examples/draw_page.py 3 --text quran-uthmani.txt          with a text of your own
    python3 examples/draw_page.py 3 --text T --hide 2:8 --out p.html  hide everything from ayah 2:8 on

The text is not part of this project. Get "Uthmani", version 1.1, as "Text (with aya numbers)"
from https://tanzil.net/download. A font such as Amiri Quran (SIL Open Font License) goes in with --font.
Needs only Python 3.9 or newer.
"""
import argparse
import base64
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUB, SAJDA = "\u06de", "\u06e9"
PAUSE = set("\u06d6\u06d7\u06d8\u06d9\u06da\u06db\u06dc")
DIGITS = str.maketrans("0123456789", "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669")
STYLE = """
body{margin:0;padding:24px;background:#efeae2;display:flex;flex-wrap:wrap;gap:24px;justify-content:center;
 font-family:system-ui,sans-serif;color:#1f1f1d}
.page{width:600px;background:#fffdf7;border:3px double #357a5a;border-radius:6px;padding:20px 28px;box-sizing:border-box}
.line{height:58px;display:flex;align-items:center;justify-content:space-between;direction:rtl;white-space:nowrap}
.centred{justify-content:center;gap:9px}
.head{height:116px;justify-content:center}.head span{border:1px solid #357a5a;border-radius:8px;padding:8px 60px;color:#357a5a}
.line>*{flex:none}
.w{font:26px/58px "Page Font","Amiri Quran",serif}.w.no{visibility:hidden}
.n{font-size:11px;background:#e5eee6;border-radius:4px;padding:6px 3px;direction:ltr}
.n.end{background:#357a5a;color:#fff;border-radius:12px;padding:5px 7px}.n.rub{background:#f3e3c0}
.foot{text-align:center;font-size:13px;color:#6b675f;padding-top:10px}
"""
# a line that a font makes too wide for the page is drawn narrower as a whole
FIT = """<script>document.fonts.ready.then(()=>{for(const l of document.querySelectorAll(".line")){
const w=[...l.children].reduce((s,c)=>s+c.offsetWidth,0)+8*(l.children.length-1);
if(w>l.clientWidth){l.style.width=w+"px";l.style.transformOrigin="left";l.style.transform=`scaleX(${(l.parentElement.clientWidth-56)/w})`}}})</script>"""


def key(item):
    """Where an item stands in the Quran: (surah, ayah, place). The star comes before the words, the ring after."""
    surah, ayah, word = item.split(":")
    return int(surah), int(ayah), {"R": 0, "E": 10 ** 6}.get(word) if word in "RE" else int(word)


def read_text(path, counts):
    """{'2:255:3': word}. Signs that stand alone go with the word before them. Every ayah's count is compared."""
    words = {}
    with open(path, encoding="utf-8") as f:
        for row in f:
            parts = row.rstrip("\n").split("|")
            if len(parts) != 3 or not parts[0].isdigit():
                continue
            surah, ayah, tokens = int(parts[0]), int(parts[1]), parts[2].split()
            if ayah == 1 and surah not in (1, 9):
                tokens = tokens[4:]  # Tanzil writes the basmala into the first ayah
            n = 0
            for t in tokens:
                if t == RUB:
                    continue
                if t == SAJDA or set(t) <= PAUSE:
                    words[f"{surah}:{ayah}:{n}"] += t
                    continue
                n += 1
                words[f"{surah}:{ayah}:{n}"] = t
            if n != counts[surah, ayah]:
                raise SystemExit(f"{surah}:{ayah}: this text has {n} words, the layout {counts[surah, ayah]}. Use Tanzil Uthmani 1.1.")
    if len(words) != sum(counts.values()):
        raise SystemExit("this text does not hold all 6,236 ayahs")
    return words


def show(item, words, hide):
    surah, ayah, word = item.split(":")
    if words is None:
        kind, label = {"E": ("n end", ayah), "R": ("n rub", "R")}.get(word, ("n", item))
        return f'<span class="{kind}">{label}</span>'
    label = {"E": "\u06dd" + ayah.translate(DIGITS), "R": RUB}.get(word) or words[item]
    hidden = " no" if hide and key(item) >= hide and word not in "RE" else ""
    return f'<span class="w{hidden}">{html.escape(label)}</span>'


def draw(page, words=None, hide=None):
    out = ['<div class="page">']
    for line in page["lines"]:
        if line["kind"] == "surah_header":
            out.append(f'<div class="line head"><span>surah {line["surah"]}</span></div>')
        elif line["kind"] == "basmala":
            text = '<span class="n">basmala</span>' if words is None else \
                f'<span class="w">{" ".join(words[f"1:1:{i}"] for i in range(1, 5))}</span>'
            out.append(f'<div class="line centred">{text}</div>')
        else:
            centred = " centred" if line["kind"] == "centred_text" else ""
            out.append(f'<div class="line{centred}">' + "".join(show(i, words, hide) for i in line["items"]) + "</div>")
    out.append(f'<div class="foot">page {page["page"]} of 521 ({page["page_plus_one"]} in apps that count from 2)</div></div>')
    return "\n".join(out)


def main():
    a = argparse.ArgumentParser(description="Draws pages of the layout as one HTML file.")
    a.add_argument("pages", nargs="+", type=int, metavar="PAGE", help="1 to 521")
    a.add_argument("--text", help="Tanzil Uthmani 1.1, with aya numbers")
    a.add_argument("--font", help="a font file for the text (woff2 or ttf)")
    a.add_argument("--hide", metavar="SURAH:AYAH", help="hide the words from this ayah on; their places stay")
    a.add_argument("--out", default="page.html")
    o = a.parse_args()
    if any(not 1 <= p <= 521 for p in o.pages):
        a.error("pages go from 1 to 521")
    if (o.hide or o.font) and not o.text:
        a.error("--hide and --font need --text")
    with open(os.path.join(ROOT, "data", "shamarly-layout.json"), encoding="utf-8") as f:
        pages = json.load(f)["pages"]
    words = None
    if o.text:
        counts = {}
        for page in pages:
            for line in page["lines"]:
                for item in line.get("items", []):
                    surah, ayah, word = item.split(":")
                    if word.isdigit():
                        counts[int(surah), int(ayah)] = max(int(word), counts.get((int(surah), int(ayah)), 0))
        words = read_text(o.text, counts)
    font = ""
    if o.font:
        with open(o.font, "rb") as f:
            font = f'@font-face{{font-family:"Page Font";src:url(data:font/{o.font.rsplit(".", 1)[-1]};base64,{base64.b64encode(f.read()).decode()})}}'
    hide = tuple(map(int, o.hide.split(":"))) + (0,) if o.hide else None
    body = "\n".join(draw(pages[p - 1], words, hide) for p in o.pages)
    with open(o.out, "w", encoding="utf-8") as f:
        f.write(f'<!DOCTYPE html>\n<html lang="ar"><head><meta charset="utf-8"><title>Shamarly layout</title><style>{font}{STYLE}</style></head>\n<body>{body}{FIT}</body></html>\n')
    print("wrote", o.out)


if __name__ == "__main__":
    main()
