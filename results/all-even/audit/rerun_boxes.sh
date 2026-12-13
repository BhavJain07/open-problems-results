#!/bin/bash
# Audit re-run (2026-12-12): sequential, one niced process.  6x5x4 closes the gap in the
# face-restricted 6x5x5 run (a set missing a y- or z-face of 6x5x5 fits in a 6x5x4 box up to
# a coordinate permutation; missing an x-face it fits in 5x5x5).
PY=/tmp/ae_venv/bin/python
S=results/all-even/scripts/ae3.py
for b in "5 4 4" "5 5 4" "6 5 4" "5 5 5"; do
  echo "== box $b ae (unrestricted)"; /usr/bin/time -p $PY $S --box $b --mode ae 2>&1 | grep -v "^[0-9]* \["
done
echo "== box 6 5 5 ae --faces"; /usr/bin/time -p $PY $S --box 6 5 5 --mode ae --faces 2>&1 | grep -v "^[0-9]* \["
echo "== C3 [-2,2]^3 ae"; /usr/bin/time -p $PY $S --box 2 2 2 --center --group C3 --mode ae 2>&1 | grep -v "^[0-9]* \["
