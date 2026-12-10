#!/bin/bash
# exhaustive-by-d0 search for w=9 k=9, stop at first code. d0=8 already done (v2): none.
cd results/raid6-min-density
for d in 7 6 5 4 3 2 0; do
  nice src/mdsearch3 9 9 0 $d >> runs/w9k9_first.txt 2>> runs/w9k9_first.err
  if grep -q CODE runs/w9k9_first.txt; then break; fi
done
