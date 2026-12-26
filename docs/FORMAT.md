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
