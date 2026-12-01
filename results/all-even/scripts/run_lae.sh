#!/bin/bash
# usage: run_lae.sh EXTRAFLAGS "a b c" ...
flags=$1; shift
for b in "$@"; do
  echo "== box $b flags=$flags"
  timeout 1800 .venv/bin/python scripts/ae3.py --box $b --mode lae $flags 2>&1 | tail -4 | cut -c1-800
done
