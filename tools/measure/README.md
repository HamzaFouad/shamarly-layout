# How the word places were measured

These are the programs that made `data/word-positions.json`. They are here so that you can see what was done. You do not need them to use the file.

They do not run from this folder alone. You need the page pictures (Quran for Android, width 1200), the Tanzil Uthmani text 1.1, and Python with numpy, scipy, OpenCV and Pillow. None of these is in this project. `base.py` says where each is looked for.

| Step | Program | Does |
|---|---|---|
| 1 | `rowsfit.py`, `pieces.py` | finds the rows and the rings, and cuts the ink into pieces |
| 2 | `align.py` | matches the letter groups of each line to the pieces, right to left. It learns the letters from the sure lines |
| 3 | `split.py` | cuts pieces that hold ink of two words, finds small free letters |
| 4 | `marks.py`, `signcut.py`, `dotcut.py` | gives every dot, vowel sign and pause mark to its word, and cuts off signs that touch a letter of the next word |
| 5 | `owner.py`, `borders.py` | gives every inked point to a word, then draws the borders between them |
| 6 | `odd.py`, `count.py`, `signg.py`, `kinds.py`, `pausecheck.py`, `sib.py`, `cuts.py`, `miss.py`, `miss2.py`, `seams.py`, `noown.py`, `lone.py`, `tails.py`, `rims.py`, `alefs.py`, `silah.py`, `side.py`, `hooks.py` | look for doubtful words. `count.py` names each sign by its shape and counts them for every word |
| 7 | `unsure.py`, `export.py` | marks the unsure words, writes the file, reads it back, and rebuilds every word from it |

`mkhand.py`, `auto.json`, `signcut.json`, `dotcut.json`, `basfix.json` and the lists in `dotcut.py` and `owner.py` hold the corrections made after looking at the pictures. A number there is an ink piece of that page.

The order of the words comes from the checked line file. No word places of another app or project were used.
