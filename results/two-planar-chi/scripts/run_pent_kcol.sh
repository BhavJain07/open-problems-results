#!/bin/bash
# Chromatic number of all optimal 2-planar graphs with f faces (3-connected pentangulation
# + pentagram in every face; n = 3f/2 + 2), streamed: plantri dual -> kcol (no files).
cd "$(dirname "$0")/.."
for f in "$@"; do
  e=$((5*f/2))
  echo "f=$f start $(date)" >> logs/pent_kcol.log
  ./tools/plantri -pm5 -e$e -d $f 2>> logs/pent_kcol.log | ./tools/kcol pc 7 7 > results/pent_f${f}_chi7plus.txt 2>> logs/pent_kcol.log
  echo "f=$f end $(date)" >> logs/pent_kcol.log
done
