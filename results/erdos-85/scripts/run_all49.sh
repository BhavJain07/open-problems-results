#!/bin/bash
cd $(dirname $0)/..
mkdir -p results/cert49
python3 -c "
L=[l.strip() for l in open('results/mvec_reps.txt') if l.strip()]
L.sort(key=lambda m:(-sum(map(int,m)),m))
for m in L:
    d = 12 if sum(map(int,m))>=14 else 10
    print(m, d)
" | xargs -n2 -P${1:-4} sh -c 'bash scripts/case49.sh $0 300 $1'
echo ALLDONE >> results/cert49/summary.txt
