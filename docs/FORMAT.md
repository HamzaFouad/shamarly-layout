# The format

Status: **pre-release**, version 0.1.0. Not yet approved by human reviewers.

There is no Quran text here. Each word is named by three numbers.

## Names

| Name | Meaning |
|---|---|
| `2:255:3` | surah 2, ayah 255, word 3 |
| `2:255:E` | the end sign of the ayah, the ring with its number |
| `2:26:R` | the quarter sign (rub al-hizb, a star) before the ayah |

**How words are counted.** A word is what stands between two spaces, starting at 1 in each ayah. A pause mark, a star or a sajda sign that stands alone is not a word. The counts are the same as in the Tanzil Uthmani text 1.1 ([tanzil.net](https://tanzil.net)) for all 6,236 ayahs. Other sources may split a few words in another way. So first compare your own counts with `source/ayah-words.tsv`.

## Page numbers

- `page`: al-Fatiha is page 1. The last page is 521.
- `page_plus_one`: the same page plus one. Some apps count from 2 to 522.

Always say which one you use.

## Kinds of line

| `kind` | Meaning |
|---|---|
| `surah_header` | the frame with the surah's name. **It is two lines high**: this line and the next. |
| `basmala` | the basmala before a surah. Surah 1 has it as its first ayah. Surah 9 has none. |
| `text` | a full line |
| `centred_text` | a short line in the middle of the page, and all text of pages 1 and 2 |

Every page has 15 lines. Only pages 1 and 2 have 9. They are the two framed opening pages.

A surah header can stand at the foot of a page, and its first ayah on the next page. This happens 13 times.

`centred_text` is a help for drawing: in the pictures the line fills less than 90% of the width. It was measured by a program, not read by a person.

## Files in `data/`

Every file carries `status` = `pre-release` and `version` = `0.1.0`. In the CSV files they are the first two columns.

### shamarly-layout.json

`pages` → `lines` → `items`. Items go from right to left, as you read. `first` and `last` are the outermost things on the line. They can be a sign: 208 lines start with the end sign of an ayah. `first_word` and `last_word` are always words.

### shamarly-lines.csv

One row for each line: `page, page_plus_one, line, kind, surah, first, last, first_word, last_word, words, ayah_ends`. `surah` is filled for headers and basmalas only.

### shamarly-items.csv

One row for each word and sign: `page, page_plus_one, line, position, type, surah, ayah, word, id`. `type` is `word`, `ayah_end` or `rub`. `position` 1 is the rightmost.

### shamarly-ayahs.csv

One row for each ayah: `surah, ayah, words, rub_before, page, page_plus_one, line`. The page and line are those of its first word.

### shamarly-layout.sqlite

Tables `lines`, `items` and `ayahs`, with the same columns as the CSV files but without `status` and `version`. These two are in the table `info`.

### SHA256SUMS

The fingerprints of the files in `data/` and `source/`.

## Files in `source/`

Every other data file is made from these two. Fields are split by a tab. `#` starts a remark.

- `layout.tsv`: `page, line, kind, surah, centred, first, last`. Here `kind` is `header`, `basmala` or `text`.
- `ayah-words.tsv`: `surah, ayah, words, rub`. `rub` is 1 if the star stands before the ayah. This file belongs to the same pre-release.

## What is not certain

- The places of the 199 stars were compared with the print. They are the same as in the Tanzil text 1.1, except one: the print has it before 47:34, Tanzil before 47:33.
- The print's own sajda signs are not in the data.
- Pages 1 and 2 were checked against one print only.

### word-positions.json

Where each word sits. A file of its own, **pre-release**. The line files above do not need it and were not changed by it.

**Only for the classic print in Haddad's hand (521 pages).** Not for the King Fahd letters: there the widths come from the fonts. Not for the newer Shamarly print.

It holds no Quran text. It was measured by our own program from pictures of the print. No list of word places from any other project was read, copied or compared.

`pages` → `lines`. Surah headers are not in it. A basmala line has a box but no words.

| Field of a line | Meaning |
|---|---|
| `line`, `kind` | as in the line files. `kind` is `text` or `basmala` |
| `top`, `height` | the box of the line, as parts of the height of the page picture |
| `left`, `right` | its two ends, as parts of the width of the page picture, from the left edge |
| `words` | the words and signs, from right to left |
| `borders` | the borders between them: the first stands between word 1 and word 2 |
| `below` | only where ink of this line and the next reach into each other: the border between the two lines |

| Field of a word | Meaning |
|---|---|
| `id` | `2:255:3`, or `E` for the ring, `R` for the star |
| `start` | where it starts. 0 is the **right** end of the line, 1 the left end |
| `width` | how wide its ink is, as a part of the line's length |
| `sure` | `false`: we are not sure; look at it before you use it |

`start` and `width` hold for the images we measured, at any size. No other scan was tried. They span all the ink of the word, also a tail under the next word. So two neighbours may overlap.

**Borders.** Letters reach over their neighbours. A border is one number where a straight line cuts no ink. Else it is a line of a few points `[x, y]`: `x` like `start`, `y` from 0 (top of the line box) to 1 (its foot). A point may lie a little outside 0 to 1.

**To hide or colour a word**, take what lies between its two borders, inside the line's box. Where a `below` line is given, keep to your side of it: above your own `below`, and under the `below` of the line before. `tools/draw_word.py` does this in a few lines.

**The page picture.** `top`, `height`, `left` and `right` are for pictures cut like those of [Quran for Android](https://github.com/quran/quran_android) (width 1200). Use exactly those images: `tools/get_pages.py` fetches them and compares each with its fingerprint in `source/page-images.sha256`. The full-size images are not in this project and not under its licence.

A pause mark belongs to the word it stands on. The schema is `schema/word-positions.schema.json`.
