#!/usr/bin/env python3
"""Checks data/word-positions.json. Changes nothing. Exit code 0 means no fault was found.

    python3 tools/check_words.py

It proves that every word and sign of source/layout.tsv is there once and in order, that every
number is in its range, and that the borders of a line stand in order from right to left.
It cannot see the paper. Needs only Python 3.9 or newer.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUS = "pre-release"
KINDS = {"text", "basmala"}


def rows(root, *path):
    with open(os.path.join(root, *path), encoding="utf-8", newline="") as f:
        return [x.rstrip("\n").split("\t") for x in f if not x.startswith("#")]


def expected(root):
    """(page, line) -> kind and the ids that must stand there, from the checked line file"""
    order, stars = [], set()
    for s, a, n, r in rows(root, "source", "ayah-words.tsv"):
        if r == "1":
            order.append(f"{s}:{a}:R")
        order += [f"{s}:{a}:{w}" for w in range(1, int(n) + 1)] + [f"{s}:{a}:E"]
    place = {x: i for i, x in enumerate(order)}
    out = {}
    for page, line, kind, _, _, first, last in rows(root, "source", "layout.tsv"):
        if kind == "header":
            continue
        ids = order[place[first]:place[last] + 1] if kind == "text" else []
        out[(int(page), int(line))] = (kind, ids)
    return out


def number(v, low, high):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and low <= v <= high


def points(v, bad, where):
    if not (isinstance(v, list) and len(v) >= 2):
        bad.append(f"{where}: a border needs two points or more")
        return False
    for q in v:
        if not (isinstance(q, list) and len(q) == 2 and number(q[0], -1.5, 2.5) and number(q[1], -1.5, 2.5)):
            bad.append(f"{where}: this border point is wrong: {q}")
            return False
    return True


def middle(b):
    """where a border stands at half the height of the line; of several places the middle one"""
    if not isinstance(b, list):
        return b
    hits = []
    for (x0, y0), (x1, y1) in zip(b, b[1:]):
        if min(y0, y1) <= 0.5 <= max(y0, y1) and y0 != y1:
            hits.append(x0 + (x1 - x0) * (0.5 - y0) / (y1 - y0))
    hits = sorted(hits) or sorted(x for x, _ in b)
    return hits[len(hits) // 2]


def check(root=ROOT):
    bad, words, unsure = [], 0, 0
    with open(os.path.join(root, "data", "word-positions.json"), encoding="utf-8") as f:
        d = json.load(f)
    if d.get("status") != STATUS:
        bad.append("status must be " + STATUS)
    want, seen = expected(root), set()
    if [p["page"] for p in d["pages"]] != list(range(1, 522)):
        bad.append("the pages must be 1 to 521, in order")
    for p in d["pages"]:
        low = 0
        for x in p["lines"]:
            key = (p["page"], x["line"])
            where = "page %d line %d" % key
            if key in seen or key not in want:
                bad.append(f"{where}: this line must not be here")
                continue
            seen.add(key)
            kind, ids = want[key]
            if x["kind"] != kind or kind not in KINDS:
                bad.append(f"{where}: kind must be {kind}")
            if not (number(x["left"], 0, 1) and number(x["right"], 0, 1) and x["left"] < x["right"]
                    and number(x["top"], 0, 1) and number(x["height"], 0.005, 0.3) and x["top"] + x["height"] <= 1.0001):
                bad.append(f"{where}: the box is wrong")
            if x["top"] <= low:
                bad.append(f"{where}: this line must stand lower than the one before")
            low = x["top"]
            if "below" in x:
                points(x["below"], bad, where)
            if kind != "text":
                if p["page"] > 2 and x["right"] - x["left"] < 0.8:
                    bad.append(f"{where}: the basmala box is too narrow, a part of it is left out")
                if "words" in x:
                    bad.append(f"{where}: a basmala line has no words here")
                continue
            got = [w["id"] for w in x["words"]]
            if got != ids:
                bad.append(f"{where}: the words must be {ids[0]} to {ids[-1]}, all of them, in order")
                continue
            words += len(got)
            for w in x["words"]:
                if not isinstance(w["sure"], bool):
                    bad.append(f"{where}: {w['id']}: sure must be true or false")
                unsure += w["sure"] is False
                if not (number(w["start"], 0, 1) and number(w["width"], 0.002, 1) and w["start"] + w["width"] <= 1.0002):
                    bad.append(f"{where}: {w['id']}: start or width is wrong")
            c = [w["start"] + w["width"] / 2 for w in x["words"]]
            for i, (u, v) in enumerate(zip(c, c[1:])):
                if u >= v:
                    bad.append(f"{where}: {got[i + 1]} must stand left of {got[i]}")
            if min(w["start"] for w in x["words"]) > 0.0002 or max(w["start"] + w["width"] for w in x["words"]) < 0.9998:
                bad.append(f"{where}: the words must fill the line from end to end")
            if len(x["borders"]) != len(got) - 1:
                bad.append(f"{where}: there must be one border between two words")
                continue
            m = []
            for b in x["borders"]:
                if isinstance(b, list):
                    if points(b, bad, where):
                        m.append(middle(b))
                elif number(b, 0, 1):
                    m.append(b)
                else:
                    bad.append(f"{where}: this border is wrong: {b}")
            if any(v <= u - 0.03 for u, v in zip(m, m[1:])):
                bad.append(f"{where}: the borders must go from right to left")
    for key in sorted(set(want) - seen):
        bad.append("page %d line %d is missing" % key)
    return bad, words, unsure


if __name__ == "__main__":
    faults, count, open_ = check()
    for x in faults[:50]:
        print("FAULT", x)
    print(f"{count} words and signs, {open_} of them not sure, {len(faults)} faults")
    sys.exit(1 if faults else 0)
