#!/usr/bin/env python3
"""Checks the layout. Changes nothing. Exit code 0 means no fault was found.

    python3 tools/check.py

It proves that the 6,236 ayahs are all there, every word once and in order, with no gap,
on pages 1 to 521 with 15 lines, and that JSON, CSV and SQLite say the same thing.
It cannot see the paper: it does not know if a line really ends where the print ends it.
It shares no code with build.py, so one mistake cannot hide in both.
Needs only Python 3.9 or newer.
"""
import csv
import hashlib
import json
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUS, VERSION = "pre-release", "0.1.0"
PAGES, WORDS = 521, 77433
# How many ayahs each of the 114 surahs has (Kufan count, 6,236 in all).
AYAHS = [7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52, 99, 128, 111, 110, 98, 135,
         112, 78, 118, 64, 77, 227, 93, 88, 69, 60, 34, 30, 73, 54, 45, 83, 182, 88, 75, 85, 54, 53,
         89, 59, 37, 35, 38, 29, 18, 45, 60, 49, 62, 55, 78, 96, 29, 22, 24, 13, 14, 11, 11, 18, 12,
         12, 30, 52, 52, 44, 28, 28, 20, 56, 40, 31, 50, 40, 46, 42, 29, 19, 36, 25, 22, 17, 19, 26,
         30, 20, 15, 21, 11, 8, 8, 19, 5, 8, 8, 11, 11, 8, 3, 9, 5, 4, 7, 3, 6, 3, 5, 4, 5, 6]


def table(root, *path):
    with open(os.path.join(root, *path), encoding="utf-8", newline="") as f:
        return [x.rstrip("\n").split("\t") for x in f if not x.startswith("#")]


def check_source(root, bad):
    """Walk the whole Quran, line by line. Return (lines, counts) in a plain form."""
    counts = {}
    for s, a, n, r in table(root, "source", "ayah-words.tsv"):
        if (int(s), int(a)) in counts:
            bad.append(f"source: ayah {s}:{a} is listed twice")
        counts[int(s), int(a)] = (int(n), int(r))
    want = [(s, a) for s, n in enumerate(AYAHS, 1) for a in range(1, n + 1)]
    if list(counts) != want:
        bad.append("source: the list of ayahs is not the 6,236 ayahs in order")
        return [], counts
    if sum(n for n, _ in counts.values()) != WORDS or min(n for n, _ in counts.values()) < 1:
        bad.append(f"source: the ayahs do not hold {WORDS} words")

    def after(here):
        """The thing that must follow. 'R' = quarter sign, 'E' = end of ayah."""
        s, a, w = here
        if w == "R":
            return s, a, 1
        if w != "E":
            return (s, a, w + 1) if w < counts[s, a][0] else (s, a, "E")
        a += 1
        if a > AYAHS[s - 1]:
            s, a = s + 1, 1
        if s > 114:
            return None
        return s, a, "R" if counts[s, a][1] else 1

    def name(text):
        s, a, w = text.split(":")
        return int(s), int(a), w if w in ("E", "R") else int(w)

    lines, taken, seen, heads, basmalas = [], {}, [], [], []
    expect = (1, 1, 1)
    for page, line, kind, surah, centred, first, last in table(root, "source", "layout.tsv"):
        page, line = int(page), int(line)
        where = f"page {page} line {line}"
        if lines and (page, line) <= lines[-1][:2]:
            bad.append(f"{where}: out of order")
        taken.setdefault(page, []).append(line)
        if kind in ("header", "basmala"):
            surah = int(surah)
            if kind == "header":
                taken[page].append(line + 1)      # the frame of a surah name is two lines high
            (heads if kind == "header" else basmalas).append(surah)
            start = (surah, 1, "R" if counts.get((surah, 1), (0, 0))[1] else 1)
            if expect != start:
                bad.append(f"{where}: {kind} of surah {surah} is not before its first ayah")
            if kind == "basmala" and (not lines or lines[-1][2:4] != ("surah_header", surah)):
                bad.append(f"{where}: basmala of surah {surah} does not follow its header")
            lines.append((page, line, "surah_header" if kind == "header" else kind, surah, []))
            continue
        if kind != "text" or centred not in ("0", "1") or surah:
            bad.append(f"{where}: unknown kind of line")
            continue
        here, end, items = name(first), name(last), []
        if here != expect:
            bad.append(f"{where}: starts at {first}, but {expect} must come next")
        if here[:2] not in counts or end[:2] not in counts:
            bad.append(f"{where}: no such ayah")
            continue
        while here is not None:
            items.append(here)
            if here == end or len(items) > 60:
                break
            here = after(here)
        if items[-1] != end:
            bad.append(f"{where}: {last} is not reached from {first}")
            continue
        seen += items
        expect = after(end)
        lines.append((page, line, "centred_text" if centred == "1" else "text", None, items))
    if expect is not None:
        bad.append(f"the layout stops before the end of the Quran, at {expect}")
    words = [x for x in seen if isinstance(x[2], int)]
    if len(words) != WORDS or len(set(words)) != WORDS:
        bad.append(f"{len(words)} words on the lines, {len(set(words))} different ones, not {WORDS}")
    if sum(x[2] == "E" for x in seen) != 6236:
        bad.append("not 6,236 ends of ayahs")
    if sum(x[2] == "R" for x in seen) != sum(r for _, r in counts.values()):
        bad.append("a quarter sign is missing or doubled")
    if list(taken) != list(range(1, PAGES + 1)):
        bad.append(f"the pages are not 1 to {PAGES}")
    for page, used in taken.items():
        # Pages 1 and 2 are the two framed opening pages. They have 9 lines.
        if used != list(range(1, 10 if page < 3 else 16)):
            bad.append(f"page {page}: the lines are {used}")
    if heads != list(range(1, 115)):
        bad.append("not every surah has one header, in order")
    if basmalas != [s for s in range(2, 115) if s != 9]:
        bad.append("not 112 basmalas (all surahs but 1 and 9)")
    return lines, counts


def text(item):
    return None if item is None else ":".join(map(str, item))


def expected(lines, counts):
    """The three tables that every format must hold."""
    line_rows, item_rows, start = [], [], {}
    for page, line, kind, surah, items in lines:
        words = [x for x in items if isinstance(x[2], int)]
        ends = [x for x in items if x[2] == "E"]
        line_rows.append((page, page + 1, line, kind, surah, text(items[0]) if items else None,
                          text(items[-1]) if items else None, text(words[0]) if words else None,
                          text(words[-1]) if words else None, len(words), len(ends)))
        for i, x in enumerate(items):
            kind_of = {"E": "ayah_end", "R": "rub"}.get(x[2], "word")
            item_rows.append((page, page + 1, line, i + 1, kind_of, x[0], x[1],
                              x[2] if kind_of == "word" else None, text(x)))
            if x[2] == 1:
                start[x[:2]] = (page, page + 1, line)
    ayah_rows = [(*k, *v, *start.get(k, (None,) * 3)) for k, v in counts.items()]
    return line_rows, item_rows, ayah_rows


def compare(label, got, want, bad):
    if got == want:
        return
    for i, (g, w) in enumerate(zip(got, want), 1):
        if g != w:
            bad.append(f"{label}: row {i} is {g}, but source/ says {w}")
            return
    bad.append(f"{label}: {len(got)} rows, not {len(want)}")


def check_formats(root, want, bad):
    data = os.path.join(root, "data")
    columns = [
        ("lines", "status version page page_plus_one line kind surah first last first_word last_word words ayah_ends"),
        ("items", "status version page page_plus_one line position type surah ayah word id"),
        ("ayahs", "status version surah ayah words rub_before page page_plus_one line")]
    for (label, head), rows in zip(columns, want):
        with open(os.path.join(data, f"shamarly-{label}.csv"), encoding="utf-8", newline="") as f:
            got = [tuple(r) for r in csv.reader(f)]
        plain = [(STATUS, VERSION, *("" if v is None else str(v) for v in r)) for r in rows]
        compare(f"shamarly-{label}.csv", got, [tuple(head.split()), *plain], bad)

    with open(os.path.join(data, "shamarly-layout.json"), encoding="utf-8") as f:
        whole = json.load(f)
    if (whole["status"], whole["version"], whole["license"]) != (STATUS, VERSION, "CC-BY-4.0"):
        bad.append("shamarly-layout.json: status, version or license is wrong")
    line_rows, item_rows, _ = want
    ids = {}
    for r in item_rows:
        ids.setdefault((r[0], r[2]), []).append(r[8])
    got = [(p["page"], p["page_plus_one"], x["line"], x["kind"], x.get("surah"), x.get("first"), x.get("last"),
            x.get("first_word"), x.get("last_word"), x.get("items", [])) for p in whole["pages"] for x in p["lines"]]
    compare("shamarly-layout.json", got, [(*r[:9], ids.get((r[0], r[2]), [])) for r in line_rows], bad)

    path = os.path.join(data, "shamarly-layout.sqlite")
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    db = sqlite3.connect(path)
    try:
        if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            bad.append("shamarly-layout.sqlite: the file is damaged")
        info = dict(db.execute("SELECT key, value FROM info"))
        if (info.get("status"), info.get("version"), info.get("license")) != (STATUS, VERSION, "CC-BY-4.0"):
            bad.append("shamarly-layout.sqlite: status, version or license is wrong")
        orders = ("page, line", "page, line, position", "surah, ayah")
        for (label, _), order, rows in zip(columns, orders, want):
            compare(f"shamarly-layout.sqlite, table {label}",
                    db.execute(f"SELECT * FROM {label} ORDER BY {order}").fetchall(), rows, bad)
    finally:
        db.close()


def check_sums(root, bad):
    listed = set()
    with open(os.path.join(root, "data", "SHA256SUMS"), encoding="utf-8") as f:
        for row in f:
            want, name = row.split()
            listed.add(name)
            with open(os.path.join(root, *name.split("/")), "rb") as g:
                if hashlib.sha256(g.read()).hexdigest() != want:
                    bad.append(f"{name}: not the file that SHA256SUMS names")
    need = {"source/layout.tsv", "source/ayah-words.tsv", "data/shamarly-layout.json", "data/shamarly-lines.csv",
            "data/shamarly-items.csv", "data/shamarly-ayahs.csv", "data/shamarly-layout.sqlite"}
    if listed != need:
        bad.append("SHA256SUMS does not name the right files")


def check(root=ROOT, sums=True):
    """Return (list of faults, lines, counts)."""
    bad, lines, counts = [], [], {}
    try:
        lines, counts = check_source(root, bad)
        if lines and not bad:
            check_formats(root, expected(lines, counts), bad)
        if sums:
            check_sums(root, bad)
    except (OSError, ValueError, KeyError, IndexError, TypeError, sqlite3.Error) as e:
        bad.append(f"a file is missing or cannot be read: {type(e).__name__}: {e}")
    return bad, lines, counts


def main():
    bad, lines, counts = check()
    if bad:
        print("\n".join(bad[:30]))
        print(f"{len(bad)} faults")
        return 1
    print(f"good: pages 1 to {lines[-1][0]}, {sum(x[2] in ('text', 'centred_text') for x in lines):,} text lines, "
          f"{sum(n for n, _ in counts.values()):,} words of {len(counts):,} ayahs, each once and in order")
    print("good: JSON, CSV and SQLite say the same")
    print("This does not prove that the lines match the paper. People must check that.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
