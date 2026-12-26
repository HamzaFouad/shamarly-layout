# Benchmarks

Two questions: how well was the data checked, and how fast is it to use?

## 1. How well was it checked?

Six checkers went over every line, each alone. We planted errors on purpose and counted how many each one caught. A checker that misses planted errors would also miss real ones, so this number says how far to trust it.

| Checker | Lines read of 7,463 | Planted errors caught | Rate | Doubts raised | Still open |
|---|---|---|---|---|---|
| 1. AI reader (Claude Opus): first and last word of each line, blind | 7,463 | 317 of 320 | 99.1% | 27 | 0 |
| 2. AI reader (Claude Sonnet): whole lines, blind | 7,463 | 308 of 320 | 96.3% | 127 | 0 |
| 3. AI reader (Claude Sonnet): the King Fahd edition on the same pages, blind | 7,450 | 316 of 320 | 98.8% | 79 | 0 |
| 4. AI reader (Claude Opus): every word, our line beside the print | 7,463 | 340 of 340 | 100% | 14 | 0 |
| 5. Program: word shapes, ayah signs and their numbers | 7,463 | 44,772 of 44,772 | 100% | 51 | 0 |
| 6. Program: every word against two texts | 7,463 | 321 of 400 | 80.3% | 0 | 0 |

**What came out.** No line start or line end had to be changed. One real mistake was found and corrected: a quarter sign stands before 47:34, not before 47:33.

**What the planted errors were**

- Checkers 1 to 4: pictures of lines that we had altered, hidden among the real ones. The last word was taken off, the next line's word was added, or a look-alike word was put in its place. The reader was not told which ones.
- Checker 5: every line break was moved by one, two and three words, both ways.
- Checker 6: 400 changes to the table. In 80 of them a break was moved on both lines at once, and it saw only 1 of those. It caught all the other 320. Checkers 1 to 5 look at the pictures, so they can see such a break.

**What this does not prove**

- It is not 100%. "No open doubt" means only that these checkers found nothing more.
- All four AI readers are Claude models. They know the Quran, and may "see" the word they expect. They could share a blind spot.
- Checkers 1, 2, 4 and 5 look at the same pictures of the print. A fault in those pictures would fool all of them.
- Checker 3 cannot speak for pages 1 and 2. That edition has other line breaks there.
- No person has approved the data yet, and no paper copy was used.

These numbers come from our own run on 26 and 27 December 2026. The pictures are not ours to share, so you cannot repeat that run from this project alone. What you can repeat is `tools/check.py`: it proves that every word of the 6,236 ayahs is there once, in order.

## 2. How fast is it?

Apple M3, macOS, Python 3.14, SQLite 3.53. Other programs were running. Each number is the middle one of several runs.

| Question | Time |
|---|---|
| Read the whole JSON file | 21 ms |
| Make a table of all words from it | 24 ms |
| Then: where is this word? | under 0.1 µs |
| SQLite: where does this ayah begin? | 12 µs |
| SQLite: all words of one page, in order | 0.06 ms |
| Read the CSV file of the lines | 25 ms |

The JSON takes about 9 MB of memory once read in Python.

| File | Size | Packed with gzip |
|---|---|---|
| `shamarly-layout.json` | 1.76 MB | 0.34 MB |
| `shamarly-layout.sqlite` | 5.15 MB | 1.53 MB |
| `shamarly-items.csv` | 4.33 MB | 0.65 MB |
| `shamarly-lines.csv` | 0.54 MB | 0.09 MB |
| `shamarly-ayahs.csv` | 0.24 MB | 0.04 MB |

**Which one to take?** The JSON for most apps: it is small and quick to read. SQLite if you want to read one page at a time and keep nothing in memory.

Measure on your own machine:

```
python3 tools/bench.py
```
