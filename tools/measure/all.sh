#!/bin/sh
# the whole chain; see README.md for what must be there first
set -e
for s in rowsfit pieces align split marks; do python3 $s.py; done
python3 signcut.py apply
python3 dotcut.py apply
for s in marks borders odd count; do python3 $s.py; done
python3 export.py && python3 unsure.py && python3 export.py
