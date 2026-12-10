#!/bin/bash
# Re-run everything in RESULT.md. Single-threaded jobs; prefix with `nice`. Times are on an M3 Pro.
set -e
cd "$(dirname "$0")"
cc -O3 -march=native -o src/mdsearch   src/mdsearch.c      # v1: plain index-order clique DFS (slow cross-check)
cc -O3 -march=native -o src/mdsearch2  src/mdsearch2.c     # v2: exhaustive, rank test, row exact-cover branching
cc -O3 -march=native -o src/mdsearch3  src/mdsearch3.c     # v3: v2 + combinatorial criterion + row/col branching
cc -O3 -march=native -o src/twostage   src/twostage.c      # perm-level exact cover / clique + bit stage
cc -O3 -march=native -o src/bitstage_rank src/bitstage_rank.c  # independent rank-only bit stage
cc -O3 -march=native -o src/orbit      src/orbit.c         # single-orbit ansatz (exhaustive or sampled)
cc -O3 -march=native -o src/orbits     src/orbits.c        # orbit-union ansatz over a phi cycle type
cc -O2 -o src/fastcompat_test src/fastcompat_test.c       # criterion vs rank, 3.17M random cases

src/fastcompat_test                                        # expect: mismatches 0

# 1. Small w, full enumeration (seconds); class counts via the independent checker
for w in 3 4 5 6 7; do for k in $w $((w+1)); do
  src/mdsearch2 $w $k 1 2>/dev/null > runs/v2_w${w}k${k}.txt
  echo "w=$w k=$k: $(python3 src/check.py --classes runs/v2_w${w}k${k}.txt | tail -1)"
done; done

# 2. w = 8: all k=8 codes (~4 min) and all k=9 codes (~2 min)
src/mdsearch2 8 8 1 > runs/v2_w8k8.txt 2> runs/v2_w8k8.err
python3 src/check.py --classes runs/v2_w8k8.txt               # 181 codes, 52 classes (Plank lists 48)
python3 src/brute_canon.py runs/plank48.txt runs/v2_w8k8.txt  # brute force over 8!: 48, 52, union 52
src/mdsearch2 8 9 1 > runs/v2_w8k9.txt 2> runs/v2_w8k9.err    # TOTAL ... found=18 (3 classes)
src/mdsearch3 8 9 1 > runs/v3_w8k9.txt 2> runs/v3_w8k9.err    # second implementation: found=18

# 3. w = 9: k=8 exists (orbit ansatz, <1 s); k=9 impossible (two-stage, ~25 min; stage 1 alone 11 s)
src/orbit 9 7 2000 > runs/orbit_w9m7.txt && python3 src/check.py --classes runs/orbit_w9m7.txt
src/twostage 9 9 100000 > runs/ts_w9k9.txt 2> runs/ts_w9k9.err         # perm-cliques=28224 codes=0
src/twostage 9 9 0 1 0 runs/w9_latin_cliques.txt > /dev/null 2>&1      # dump the 28224 perm sets
src/bitstage_rank 9 runs/w9_latin_cliques.txt                           # rank-only re-check: 0 sets with code
src/twostage 9 9 0 1 1 > runs/ts_w9_cliquemode.txt 2>/dev/null          # stage 1 by plain clique search: 28224

# 4. w = 14, 15 (sampled orbit ansatz; seeds reproduce the files in runs/)
src/orbit 14 13 20 200000000 7  > runs/orbit_w14m13_seed7.txt   # k=14, ~50 s
src/orbit 14 14 20 100000000 11 > runs/orbit_w14m14_s11.txt     # k=15 = w+1
src/orbit 15 13 20 100000000 11 > runs/orbit_w15m13_s11.txt     # k=14
for f in codes/*.txt; do echo "$f: $(python3 src/check.py --classes $f | tr '\n' ' ')"; done
src/orbit 10 10 5 30000000 3 > runs/orbit_w10m10_s3.txt   # k=11 = w+1
src/orbit 12 12 5 30000000 3 > runs/orbit_w12m12_s3.txt   # k=13 = w+1
