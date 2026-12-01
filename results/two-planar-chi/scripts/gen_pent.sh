#!/bin/bash
# Generate all 3-connected pentangulations (duals of 3-connected 5-regular plane graphs)
# with f = 12..30 faces (n = 3f/2+2 = 20..47 vertices), planar_code format.
cd "$(dirname "$0")/.."
for f in 12 16 18 20 22 24 26 28 30; do
  e=$((5*f/2))
  ./tools/plantri -pm5 -e$e -d $f results/pent_f$f.pc 2>> logs/gen_pent.log
done
echo DONE >> logs/gen_pent.log
