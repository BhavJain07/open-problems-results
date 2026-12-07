#!/bin/sh
# run certification queue file sequentially (one core)
cd "$(dirname "$0")"
while read kind a b c; do
  python3 certify.py $kind $a $b $c
done < "$1"
