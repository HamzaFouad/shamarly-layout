# Changelog

## Not released yet

- `examples/draw_page.py`: draws any page, alone or with a text of your own.
- `tools/bench.py` and `docs/BENCHMARKS.md`.
- The checks run on Linux, macOS and Windows.
- No change in the data.

## 0.1.0 (pre-release)

- First layout: 521 pages, 7,463 text lines, 114 surah headers, 112 basmalas.
- JSON, CSV and SQLite files, made from one source.
- A checker program with tests.
- Scores of six automated checkers: no open doubt on any line.
- The quarter sign of page 429 stands before 47:34, as in the print.
- Not yet approved by human reviewers.

Added, pre-release:

- `data/word-positions.json`: where each of the 77,433 words and 6,435 signs sits on its line. A separate file. The line files did not change.
- `tools/check_words.py`, `tools/draw_word.py`, `tools/measure/`, `schema/word-positions.schema.json`.
- `tools/get_pages.py` and `source/page-images.sha256`: fetch the exact page images we measured, and refuse any other. The images are not in this project.
- Fixed: `tools/draw_word.py` drew the see-through background of the page images black.
- Small images of real pages in the README, with credit. They are not under this project's licence.
- Fixed in `word-positions.json`: small signs that belonged to no word (pages 69, 135, 165, 205, 238), a kasra of the basmala given to 70:1:1, and the boxes of the basmalas on pages 483 and 520, which left out «بسم». Ten lines changed.
- A guide in the README: which file to use for what.

Planned: pause marks.
