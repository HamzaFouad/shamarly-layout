# shamarly-layout

[اقرأ بالعربية](README.ar.md)

[![check](https://github.com/HamzaFouad/shamarly-layout/actions/workflows/check.yml/badge.svg)](https://github.com/HamzaFouad/shamarly-layout/actions/workflows/check.yml)
[![release](https://img.shields.io/github/v/release/HamzaFouad/shamarly-layout?include_prereleases&label=release)](https://github.com/HamzaFouad/shamarly-layout/releases)
[![data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-357a5a)](LICENSE-DATA)
[![code: Apache 2.0](https://img.shields.io/badge/code-Apache%202.0-357a5a)](LICENSE)

This project says which words stand on which line of the classic Shamarly mushaf: 521 pages, 15 lines a page.

Many people memorise the Quran from this print. They remember where a word stands on the page. With this data, an app can keep each word on the page and line they know.

The data files hold no Quran text, no page images and no fonts. Words are named by number: `2:255:3` is surah 2, ayah 255, word 3.

It is free for everyone, also in commercial apps. We only ask for [credit](#how-to-credit).

## The real pages

| Page 3 | Page 101 | Page 521 |
|:---:|:---:|:---:|
| ![Page 3 of the Shamarly mushaf](docs/images/real-page-3.png) | ![Page 101 of the Shamarly mushaf](docs/images/real-page-101.png) | ![Page 521 of the Shamarly mushaf](docs/images/real-page-521.png) |

This is the Shamarly mushaf («مصحف الشمرلي»), handwritten by Muhammad Saad Haddad. The images come from [Quran for Android](https://github.com/quran/quran_android). They are shown here smaller, with credit, so that you know which print this is. They are **not** under this project's licence. If you hold rights in them and want them removed, open an issue. To get all 521 pages at full size, see [Which way do you need?](#which-way-do-you-need)

## What the data gives you

| Where every word sits | Colour a word | Hide words, keep their places |
|:---:|:---:|:---:|
| ![Page 3 with a border around every word](docs/images/real-page-3-boxes.png) | ![Page 3 with six words in red](docs/images/real-page-3-coloured.png) | ![Page 3 with the words hidden from ayah 11 on](docs/images/real-page-3-hidden.png) |

This is page 3 again. [`tools/draw_word.py`](tools/draw_word.py) made all three from the page image and `data/word-positions.json`.

## Which way do you need?

| You want to | Use | Do not use |
|---|---|---|
| **A. Show the real pages**, and hide or colour words on them | the page images (`tools/get_pages.py`) with `data/word-positions.json` | another scan |
| **B. Draw the pages with a digital font**, with the same lines as Shamarly | `data/shamarly-layout.json` with your own text and font | `word-positions.json`: a font has other widths |
| **C. Only know where an ayah or a word is** | `data/shamarly-ayahs.csv`, `data/shamarly-items.csv` or the SQLite file | |

### A. The real pages

```
python3 tools/get_pages.py
python3 tools/draw_word.py 3 pages/page003.png out.png hide 2:6:3 2:7:1
```

The first command downloads the 521 page images (about 120 MB) from the server of [Quran for Android](https://github.com/quran/quran_android). The second hides two words on page 3 and needs Pillow.

**The images must be exactly the same as ours.** Another scan can be cut or stretched in another way, and then a word place can be wrong. So `source/page-images.sha256` holds a fingerprint of every page, and the command refuses a page that does not match. Do you have the images already? Check them:

```
python3 tools/get_pages.py --check FOLDER
```

In your app, keep the whole image: do not cut it. You may make it bigger or smaller, if width and height change together. The images have a see-through background, so put your page colour under them.

**The full-size images are not in this project and not under its licence.** They show Haddad's handwriting, and their source states no licence. Before you publish them, make sure that you may.

### B. A digital font

```
python3 examples/draw_page.py 3 --text quran-uthmani.txt
```

You get the Shamarly lines in the letters of your font. **It does not look like the handwritten print:**

<img src="docs/images/page-3-text.png" width="300" alt="Page 3 drawn with a digital font">

Drawn by [`examples/draw_page.py`](examples/draw_page.py), not scanned. The text is from the [Tanzil Project](https://tanzil.net) and the font is [Amiri Quran](https://github.com/aliftype/amiri); neither is in this project. The pause marks are those of that text, not of the Shamarly print. More in [Draw a page](#draw-a-page).

### C. Only the place

See [A small example](#a-small-example).

## Status

**Checked by six automated checkers; not yet approved by human reviewers. Do not ship it to readers yet.**

Version 0.1.0. Every data file says `status: "pre-release"`.

### Scores of the six checkers

<!-- SCORES:BEGIN -->
**Lines: no open doubt. No line start or end had to be changed.** This is not proof of 100%.

To test the checkers, we planted errors on purpose and counted how many they caught.

| Checker | Planted errors caught | Still open |
|---|---|---|
| 1. AI reader: line ends, blind | 317 of 320 | 0 |
| 2. AI reader: whole lines, blind | 308 of 320 | 0 |
| 3. AI reader: the King Fahd edition on the same pages, blind | 316 of 320 | 0 |
| 4. AI reader: every word, our line beside the print | 340 of 340 | 0 |
| 5. Program: word shapes, ayah signs and their numbers | 44,772 of 44,772 | 0 |
| 6. Program: every word against two texts | 321 of 400 | 0 |

How the checks were made, what they cannot prove, and how fast the files are: [docs/BENCHMARKS.md](docs/BENCHMARKS.md).

- Every doubt was looked at again at full size. The checkers found one real mistake, a quarter sign (before 47:34, not 47:33). It is corrected here.
- Checker 3 cannot speak for pages 1 and 2: that edition has other line breaks there.
- Checker 6 cannot see a line break that is moved on both lines at once. Checkers 1 to 5 can.
- The four AI readers are all Claude models. They could share a blind spot. That is why people still have to read it.
<!-- SCORES:END -->

### What people still have to do

- Read all 521 pages against a paper copy.
- A second reading, by someone who memorised the Quran from this print.
- A scholar's answer on the pause marks, before they are added.

## A small example

What stands on page 3, line 2?

```python
import json

with open("data/shamarly-layout.json", encoding="utf-8") as f:
    layout = json.load(f)

page = layout["pages"][3 - 1]
line = next(x for x in page["lines"] if x["line"] == 2)
print(line["first"], "to", line["last"])
```

```
2:6:1 to 2:6:9
```

So this line starts at word 1 of ayah 2:6 and ends at word 9.

Where does ayah 2:255 begin?

```
sqlite3 data/shamarly-layout.sqlite "SELECT page, line FROM ayahs WHERE surah = 2 AND ayah = 255"
```

```
35|8
```

## How to use it

Download the folder. There is nothing to install.

| File in `data/` | Holds |
|---|---|
| `shamarly-layout.json` | everything, page by page |
| `shamarly-lines.csv` | one row for each line |
| `shamarly-items.csv` | one row for each word and sign |
| `shamarly-ayahs.csv` | where each ayah begins |
| `shamarly-layout.sqlite` | the three tables in one database |
| `word-positions.json` | where each word sits on its line (pre-release) |

All columns are explained in [docs/FORMAT.md](docs/FORMAT.md).

To draw a page you need two more things: a Quran text or font, and permission to use it. Get them from their own source. The King Fahd Complex has fonts at [qurancomplex.gov.sa](https://qurancomplex.gov.sa/). A text is at [tanzil.net](https://tanzil.net/).

**Before you start, compare the word counts.** Some texts split a few words in another way. Then the numbers would shift. The right count for each ayah is in `source/ayah-words.tsv`.

**Page numbers.** `page` counts al-Fatiha as page 1 and ends at 521. Some apps count the same pages from 2 to 522. That number is `page_plus_one`: ours plus one.

### Draw a page

```
python3 examples/draw_page.py 3
```

This writes `page.html` with the words as numbers. With a text of your own, the page looks like the picture below:

```
python3 examples/draw_page.py 3 521 --text quran-uthmani.txt --hide 2:11
```

![Pages 521 and 101, drawn from the data](docs/images/pages-521-and-101.png)

### Check the files

Python 3.9 or newer, nothing to install:

```
python3 tools/check.py
python3 tools/build.py --check
python3 tools/check_words.py
python3 -m unittest discover -s tests
```

## Where each word sits

Status: **pre-release**. No person has approved it yet.

`data/word-positions.json` is a separate file. With it an app can hide or colour one word on a page picture. For each line it has the box. For each word and ring it has the id, the start from the **right** end of the line, and the width.

```json
{"id":"2:6:1","start":0,"width":0.0451,"sure":true}
```

Start and width are parts of the line's length, so a bigger or smaller copy of the same image fits too. **Use the exact images we measured**, see [The real pages](#a-the-real-pages). We tried no other scan. [docs/FORMAT.md](docs/FORMAT.md) explains every field.

- **Only for Haddad's classic print.** The King Fahd letters have other widths, and their fonts already give them.
- We measured it ourselves, with our own program, from pictures of the print. We did not read, copy or compare anyone else's word places. The program is in `tools/measure/`. No full-size page image is in this project.
- Where a letter reaches over its neighbour, the border is a line of a few points, so hardly any ink is cut (more than 10 points in 32 words, all marked not sure).
- 580 words and signs are marked `"sure": false`. Look at those before you use them.

How it was tested, by AI readers and programs, not by people:

| Test | Result |
|---|---|
| Every word looked at once by an AI reader | 77,433 words |
| Quiz 1, new readers, words picked over all 521 pages | 11,866 words: no word in the wrong place, about 30 with a dot or vowel sign of a neighbour |
| Quizzes 2 to 9, each with new words and new readers | 22,548 words: no word in the wrong place, about 30 with a small fault (one sign, or the end of a letter), between 2 and 10 in each quiz |
| Quiz 10, again new words and new readers | 2,811 words: no mistake found |
| Wrong entries we planted in the ten quizzes | 2,002 of 2,375 found: 95% of the wrong letters and words, but only 62% of the wrong single signs |

Every fault was repaired, and its kind was searched on all pages. The last quiz found nothing, but the readers miss about 4 of 10 wrong single signs. So expect that up to about 1 word in 1,000 still has a dot, a vowel sign or a letter end on the wrong side.

To try it on your own page picture (needs Pillow):

```
python3 tools/draw_word.py -h
```

## How to credit

Put this line in your app's About or licences page. Keep the link:

```
Shamarly page layout by Tasmee (tasmee.net), CC BY 4.0 - https://github.com/HamzaFouad/shamarly-layout
```

If you changed the data, say so there.

## Is your copy the same print?

This is the classic print, in the hand of the calligrapher Muhammad Saad Haddad. Its pages may stop in the middle of an ayah. Ours do so on 368 of 521 pages.

Open your copy at these pages. In the classic print they end **inside** an ayah:

| Our page | Page if yours starts at 2 | First on the page | Last on the page |
|---|---|---|---|
| 3 | 4 | 2:5, word 1 | 2:16, word 5 |
| 4 | 5 | 2:16, word 6 | 2:24, word 11 |
| 50 | 51 | 3:80, word 1 | 3:89, word 9 |
| 100 | 101 | 5:92, word 6 | 5:99, word 5 |
| 150 | 151 | 8:59, word 3 | 8:67, word 17 |
| 256 | 257 | 19:49, word 10 | 19:63, word 3 |
| 300 | 301 | 25:6, word 8 | 25:18, word 18 |
| 350 | 351 | 33:9, word 1 | 33:19, word 2 |
| 400 | 401 | 41:6, word 15 | 41:16, word 13 |
| 500 | 501 | 79:35, word 1 | 80:18, word 2 |

- **Every page ends with a whole ayah?** Then you have the newer Shamarly print, or another mushaf. This data is not for it.
- **604 pages?** That is the Madinah mushaf. This data is not for it.
- **The King Fahd edition on Shamarly pages?** It is almost the same. In the pictures we compared, pages 1 and 2 have other line breaks. The end sign of 19:58, 27:26 and 114:5 stands at the start of the next line.

## How it was made

1. A program matched pictures of the print with the order of the words. This gave a first table.
2. The table was compared with pictures of two prints. They agree on 7,447 of 7,463 text lines. The other 16 lines rest on Haddad's print alone: 13 on pages 1 and 2, and one each on pages 256, 316 and 521.
3. In an earlier check, two AI readers looked at both ends of every text line. No line break had to be changed. Both were the same kind of AI, so they could share a blind spot.
4. Six new checkers went over every line again, each alone. See [Scores](#scores-of-the-six-checkers).
5. `tools/check.py` proves that every word of the 6,236 ayahs is there once, in order, with no gap.

What we know is weak:

- Page 18, line 2: in the pictures the ring of ayah 131 is badly inked. A person should look at it.
- Ten ayah numbers are blurred by ink in the pictures we used. The order of the ayahs and the second print agree with ours: 2:34, 2:131, 2:134, 2:233, 4:138, 10:73, 16:53, 17:36, 26:134 and 75:34.
- No paper copy was used yet, only pictures.

### Pictures we compared

Only the small page images at the top of this page are in this project.

- The classic print: the "Shemerly" pages of [Quran for Android](https://github.com/quran/quran_android).
- The King Fahd edition on the same pages: [m-qpc-shamarly](https://github.com/quran8vs/m-qpc-shamarly) and [shamarly-pages](https://github.com/cooolv/shamarly-pages). Both show the same edition, so they count as one.

The file of ayah positions from Quran for Android helped our program find the lines in the pictures.

We also looked at the word data of [quran-shamarly-data](https://github.com/ElshazlyGSM/quran-shamarly-data), only as a hint for where to look. We thank them all.

## What this does not give you

The licence covers our own work only: the tables, the documents and the code. It gives you **no right** to:

- the Shamarly print, its pictures or its name,
- the fonts of the King Fahd Complex,
- any Quran text.

This is an independent project. The Shamarly press, the calligrapher's family, the King Fahd Complex and the projects named above did not endorse it.

## Planned

| Part | State |
|---|---|
| Pause marks of the Shamarly print, with counts | planned |
| Position of each word on its line | **pre-release**, see [Where each word sits](#where-each-word-sits) |

## You found a wrong line?

Please tell us. Open an issue here and choose "Wrong line". Give the page, the line, and what your paper copy shows.

## You want to help?

Every change comes in by a pull request, ours too. How to do it: [CONTRIBUTING.md](CONTRIBUTING.md). How we treat each other: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). What changed: [CHANGELOG.md](CHANGELOG.md).

## Licences

- Data and documents: [CC BY 4.0](LICENSE-DATA)
- Code: [Apache 2.0](LICENSE), with [NOTICE](NOTICE)
