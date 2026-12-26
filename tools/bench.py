#!/usr/bin/env python3
"""Measures how long common questions take, and how large the files are.

    python3 tools/bench.py

Every number is the middle one of several runs, on your machine. Needs only Python 3.9 or newer.
"""
import csv
import gzip
import json
import os
import platform
import sqlite3
import statistics
import time
import tracemalloc

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def path(name):
    return os.path.join(DATA, name)


def middle(work, runs):
    """The middle time of `runs` runs, in milliseconds."""
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        work()
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times)


def load():
    with open(path("shamarly-layout.json"), encoding="utf-8") as f:
        return json.load(f)["pages"]


def index(pages):
    return {item: (page["page"], line["line"]) for page in pages for line in page["lines"] for item in line.get("items", [])}


def read_csv():
    with open(path("shamarly-lines.csv"), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    pages = load()
    where = index(pages)
    db = sqlite3.connect(path("shamarly-layout.sqlite"))
    ids = list(where)[:: len(where) // 1000]
    ayahs = [tuple(map(int, i.split(":")[:2])) for i in ids]

    def in_index():
        for i in ids:
            where[i]

    def in_sqlite():
        for a in ayahs:
            db.execute("SELECT page, line FROM ayahs WHERE surah = ? AND ayah = ?", a).fetchone()

    def page_in_sqlite():
        for p in range(1, 522, 5):
            db.execute("SELECT id FROM items WHERE page = ? ORDER BY line, position", (p,)).fetchall()

    tracemalloc.start()
    kept = load()
    memory = tracemalloc.get_traced_memory()[0] / 1e6
    tracemalloc.stop()
    del kept

    print(f"{platform.system()} {platform.machine()}, Python {platform.python_version()}, SQLite {sqlite3.sqlite_version}\n")
    print("| Question | Time |\n|---|---|")
    print(f"| Read the whole JSON file | {middle(load, 15):.0f} ms |")
    print(f"| Make a table of all words from it | {middle(lambda: index(pages), 15):.0f} ms |")
    print(f"| Then: where is this word? | {middle(in_index, 50) / len(ids) * 1000:.2f} µs |")
    print(f"| SQLite: where does this ayah begin? | {middle(in_sqlite, 15) / len(ayahs) * 1000:.0f} µs |")
    print(f"| SQLite: all words of one page, in order | {middle(page_in_sqlite, 7) / 105:.2f} ms |")
    print(f"| Read the CSV file of the lines | {middle(read_csv, 15):.0f} ms |")
    print(f"\nThe JSON takes {memory:.0f} MB of memory once read in Python.\n")
    print("| File | Size | Packed with gzip |\n|---|---|---|")
    for name in sorted(os.listdir(DATA)):
        if name != "SHA256SUMS":
            with open(path(name), "rb") as f:
                raw = f.read()
            print(f"| `{name}` | {len(raw) / 1e6:.2f} MB | {len(gzip.compress(raw, 9, mtime=0)) / 1e6:.2f} MB |")


if __name__ == "__main__":
    main()
