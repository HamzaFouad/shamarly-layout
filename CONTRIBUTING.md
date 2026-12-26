# How to help

Thank you. The best help is a paper copy and a careful eye.

## You found a wrong line

1. First make sure your copy is the same print. See "Is your copy the same print?" in the [README](README.md).
2. Open an issue with the form "Wrong line".
3. Give the page, the line, and what the paper shows. If you can, say the year and publisher of your copy.

Please do not upload scans or photos of the print. Words are enough.

One report is enough to stop a line. We look at that line again before anything else.

## You want to change a file

- Line breaks: change `source/layout.tsv` only. A break sits on two lines, so change both.
- Never edit files in `data/` by hand. Run `python3 tools/build.py`.
- Then run:

```
python3 tools/check.py
python3 -m unittest discover -s tests
```

- Say in the pull request which paper copy you looked at.

## What we do not take

- Pictures, scans or fonts.
- Quran text. This project only names words by number.
- Data copied from another project.
- A change made from memory. Look at the paper.

By sending a change you agree that it is shared under the licences here: CC BY 4.0 for data and documents, Apache 2.0 for code.
