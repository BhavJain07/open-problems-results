#!/bin/bash
# LRAT cross-check of small prime-p non-existence cells (J=3, girth 8):
# sat3.py encoding -> CaDiCaL LRAT proof -> cake_lpr; proof deleted after checking.
cd "$(dirname "$0")/.."
T=results/five-sages/tools
for c in "$@"; do L=${c%:*}; p=${c#*:}
  f=sat/L${L}_p${p}; python3 src/sat3.py $L $p > $f.cnf
  s=$(date +%s); r=$(nice $T/cadical -q --lrat --binary=false $f.cnf $f.lrat | grep '^s ')
  sz=$(ls -l $f.lrat | awk '{print $5}')
  v=$(nice $T/cake_lpr $f.cnf $f.lrat | grep '^s ')
  echo "L=$L p=$p cadical: $r | proof bytes=$sz | cake_lpr: $v | $(( $(date +%s)-s ))s"
  rm -f $f.lrat $f.cnf
done
