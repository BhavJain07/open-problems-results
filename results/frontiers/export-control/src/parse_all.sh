#!/bin/sh
# parse_all.sh SRCDIR HTMLDIR OUTPREFIX : parse 24 languages (sequential, niced)
for L in EN BG ES CS DA DE ET EL FR GA HR IT LV LT HU MT NL PL PT RO SK SL FI SV; do
  nice -n 15 python3 -I "$1/parse_oj.py" "$2/$L.html" "$3_$L.jsonl"
done
