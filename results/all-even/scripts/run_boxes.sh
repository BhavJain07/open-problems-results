#!/bin/bash
# usage: run_boxes.sh MODE GROUP CENTER(0/1) "a b c" "a b c" ...
mode=$1; group=$2; center=$3; shift 3
for b in "$@"; do
  echo "== box $b mode=$mode group=$group center=$center"
  c=""; [ "$center" = 1 ] && c="--center"
  timeout 1800 .venv/bin/python scripts/ae3.py --box $b $c --mode $mode --group $group 2>&1 | cut -c1-400
done
