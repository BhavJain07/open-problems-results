#!/bin/bash
# n=14, a=2 case: H 6-critical on 12 vertices, 32..35 edges, min degree >= 5.
# Stage 1: all connected such graphs that are not 5-colourable (8 parallel slices).
cd "$(dirname "$0")/.."
for i in 0 1 2 3 4 5 6 7; do
  ( ./tools/geng -c -d5 -q 12 32:35 $i/8 | ./tools/kcol g6 5 > results/h12_chi6_part$i.g6 2> logs/h12_part$i.log ) &
done
wait
cat results/h12_chi6_part?.g6 > results/h12_chi6.g6
echo STAGE1_DONE >> logs/h12_stage.log
./tools/venv/bin/python scripts/small_critical.py 2 12 32 35 < results/h12_chi6.g6 > results/join_a2_h12.json 2>> logs/h12_stage.log
echo STAGE2_DONE >> logs/h12_stage.log
