#!/usr/bin/env python3
"""Makes every file in data/ from the two files in source/.

    python3 tools/build.py           write data/
    python3 tools/build.py --check   write nothing; say if data/ is not what source/ gives

Needs only Python 3.9 or newer. The same source gives the same bytes on every run.
One thing to know: another release of SQLite may lay out the .sqlite file in another way, with
the same content. If the file in data/ already holds the right content, it is kept as it is.
"""
import csv
import hashlib
import io
import json
import os
import sqlite3
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = "0.1.0"
STATUS = "pre-release"
CREDIT = "Shamarly page layout by Tasmee (tasmee.net), CC BY 4.0"
LINK = "https://github.com/HamzaFouad/shamarly-layout"
INFO = [
    ("name", "shamarly-layout"),
    ("version", VERSION),
    ("status", STATUS),
    ("warning", "Not yet approved by human reviewers. Do not ship it to readers yet."),
    ("license", "CC-BY-4.0"),
    ("credit", CREDIT),
    ("link", LINK),
    ("page_numbers", "page: al-Fatiha is page 1, the last page is 521. "
                     "page_plus_one: the same page in apps that count from 2 to 522."),
]
LINE_COLUMNS = ["status", "version", "page", "page_plus_one", "line", "kind", "surah",
                "first", "last", "first_word", "last_word", "words", "ayah_ends"]
ITEM_COLUMNS = ["status", "version", "page", "page_plus_one", "line", "position",
                "type", "surah", "ayah", "word", "id"]
AYAH_COLUMNS = ["status", "version", "surah", "ayah", "words", "rub_before",
                "page", "page_plus_one", "line"]
KINDS = {("header", "1"): "surah_header", ("basmala", "1"): "basmala",
         ("text", "0"): "text", ("text", "1"): "centred_text"}
FILES = ["shamarly-layout.json", "shamarly-lines.csv", "shamarly-items.csv",
         "shamarly-ayahs.csv", "shamarly-layout.sqlite"]


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return [r.rstrip("\n").split("\t") for r in f if r.strip() and not r.startswith("#")]


def read_source(root):
    """Return (lines, ayahs). A line holds its items: (type, surah, ayah, word or None, id)."""
    ayahs = [tuple(map(int, r)) for r in rows(os.path.join(root, "source", "ayah-words.tsv"))]
    items = []
    for surah, ayah, words, rub in ayahs:
        a = f"{surah}:{ayah}"
        if rub:
            items.append(("rub", surah, ayah, None, a + ":R"))
        items += [("word", surah, ayah, w, f"{a}:{w}") for w in range(1, words + 1)]
        items.append(("ayah_end", surah, ayah, None, a + ":E"))
    place = {item[4]: i for i, item in enumerate(items)}
    lines = []
    for page, line, kind, surah, centred, first, last in rows(os.path.join(root, "source", "layout.tsv")):
        row = {"page": int(page), "line": int(line), "kind": KINDS[kind, centred],
               "surah": int(surah) if surah else None, "items": []}
        if kind == "text":
            row["items"] = items[place[first]:place[last] + 1]
            if not row["items"]:
                raise ValueError(f"page {page} line {line}: the last word comes before the first")
        lines.append(row)
    return lines, ayahs


def tables(lines, ayahs):
    line_rows, item_rows, start = [], [], {}
    for r in lines:
        page, n, items = r["page"], r["line"], r["items"]
        words = [i[4] for i in items if i[0] == "word"]
        line_rows.append([page, page + 1, n, r["kind"], r["surah"],
                          items[0][4] if items else None, items[-1][4] if items else None,
                          words[0] if words else None, words[-1] if words else None,
                          len(words), sum(i[0] == "ayah_end" for i in items)])
        for position, (kind, surah, ayah, word, name) in enumerate(items, 1):
            item_rows.append([page, page + 1, n, position, kind, surah, ayah, word, name])
            if word == 1:
                start[surah, ayah] = (page, page + 1, n)
    ayah_rows = [[*a, *start[a[:2]]] for a in ayahs]
    return line_rows, item_rows, ayah_rows


def make_json(lines):
    out = ["{"]
    out += [f"{json.dumps(k)}: {json.dumps(v)}," for k, v in INFO]
    out.append('"pages": [')
    pages = {}
    for r in lines:
        pages.setdefault(r["page"], []).append(r)
    blocks = []
    for page, page_lines in pages.items():
        texts = []
        for r in page_lines:
            d = {"line": r["line"], "kind": r["kind"]}
            if r["surah"]:
                d["surah"] = r["surah"]
            else:
                names = [i[4] for i in r["items"]]
                words = [i[4] for i in r["items"] if i[0] == "word"]
                d.update(first=names[0], last=names[-1],
                         first_word=words[0] if words else None,
                         last_word=words[-1] if words else None, items=names)
            texts.append(json.dumps(d, separators=(",", ":")))
        blocks.append(f'{{"page": {page}, "page_plus_one": {page + 1}, "lines": [\n'
                      + ",\n".join(texts) + "\n]}")
    out.append(",\n".join(blocks))
    out.append("]\n}\n")
    return "\n".join(out).encode("utf-8")


def make_csv(columns, table):
    f = io.StringIO(newline="")
    w = csv.writer(f, lineterminator="\n")
    w.writerow(columns)
    w.writerows([STATUS, VERSION, *r] for r in table)
    return f.getvalue().encode("utf-8")


def make_sqlite(line_rows, item_rows, ayah_rows):
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "x.sqlite")
        db = sqlite3.connect(path)
        db.executescript("""
            PRAGMA page_size = 4096;
            PRAGMA journal_mode = OFF;
            CREATE TABLE info (key TEXT PRIMARY KEY, value TEXT NOT NULL) WITHOUT ROWID;
            CREATE TABLE lines (page INTEGER NOT NULL, page_plus_one INTEGER NOT NULL, line INTEGER NOT NULL,
                kind TEXT NOT NULL, surah INTEGER, first TEXT, last TEXT, first_word TEXT, last_word TEXT,
                words INTEGER NOT NULL, ayah_ends INTEGER NOT NULL, PRIMARY KEY (page, line)) WITHOUT ROWID;
            CREATE TABLE items (page INTEGER NOT NULL, page_plus_one INTEGER NOT NULL, line INTEGER NOT NULL,
                position INTEGER NOT NULL, type TEXT NOT NULL, surah INTEGER NOT NULL, ayah INTEGER NOT NULL,
                word INTEGER, id TEXT NOT NULL, PRIMARY KEY (page, line, position)) WITHOUT ROWID;
            CREATE TABLE ayahs (surah INTEGER NOT NULL, ayah INTEGER NOT NULL, words INTEGER NOT NULL,
                rub_before INTEGER NOT NULL, page INTEGER NOT NULL, page_plus_one INTEGER NOT NULL,
                line INTEGER NOT NULL, PRIMARY KEY (surah, ayah)) WITHOUT ROWID;
        """)
        with db:
            db.executemany("INSERT INTO info VALUES (?,?)", INFO)
            db.executemany("INSERT INTO lines VALUES (?,?,?,?,?,?,?,?,?,?,?)", line_rows)
            db.executemany("INSERT INTO items VALUES (?,?,?,?,?,?,?,?,?)", item_rows)
            db.executemany("INSERT INTO ayahs VALUES (?,?,?,?,?,?,?)", ayah_rows)
            db.execute("CREATE INDEX items_by_ayah ON items (surah, ayah, word)")
        db.close()
        with open(path, "rb") as f:
            data = bytearray(f.read())
    # SQLite notes here which release wrote the file. A fixed number keeps the bytes the same everywhere.
    data[96:100] = (3040000).to_bytes(4, "big")
    return bytes(data)


def dump(path):
    """All that an SQLite file holds, as text. None if it cannot be read."""
    if not os.path.isfile(path):
        return None
    db = sqlite3.connect(path)
    try:
        return "\n".join(db.iterdump())
    except sqlite3.Error:
        return None
    finally:
        db.close()


def keep_same_sqlite(root, data):
    """Give back the bytes in data/ if they hold the same as the new ones."""
    path = os.path.join(root, "data", FILES[-1])
    with tempfile.TemporaryDirectory() as folder:
        new = os.path.join(folder, "new.sqlite")
        with open(new, "wb") as f:
            f.write(data)
        if dump(path) != dump(new):
            return data
    with open(path, "rb") as f:
        return f.read()


def build(root=ROOT):
    """Return {file name: bytes} for the folder data/."""
    lines, ayahs = read_source(root)
    line_rows, item_rows, ayah_rows = tables(lines, ayahs)
    made = dict(zip(FILES, [make_json(lines), make_csv(LINE_COLUMNS, line_rows),
                            make_csv(ITEM_COLUMNS, item_rows), make_csv(AYAH_COLUMNS, ayah_rows),
                            make_sqlite(line_rows, item_rows, ayah_rows)]))
    made[FILES[-1]] = keep_same_sqlite(root, made[FILES[-1]])
    sums = {"data/" + n: b for n, b in made.items()}
    for n in ("source/ayah-words.tsv", "source/layout.tsv"):
        with open(os.path.join(root, *n.split("/")), "rb") as f:
            sums[n] = f.read()
    made["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(sums[n]).hexdigest()}  {n}\n" for n in sorted(sums)).encode()
    return made


def main(arguments):
    if arguments not in ([], ["--check"]):
        print(__doc__)
        return 2
    made, wrong = build(), []
    for name, data in made.items():
        path = os.path.join(ROOT, "data", name)
        if arguments:
            try:
                with open(path, "rb") as f:
                    same = f.read() == data
            except FileNotFoundError:
                same = False
            if not same:
                wrong.append(name)
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            print(f"wrote data/{name}  {len(data):,} bytes")
    if wrong:
        print("Not what source/ gives: " + ", ".join(wrong) + ". Run: python3 tools/build.py")
        return 1
    if arguments:
        print("good: data/ is exactly what source/ gives")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
