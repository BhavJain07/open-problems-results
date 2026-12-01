#!/bin/bash
cd $(dirname $0)/..
for n in $(seq 23 36); do for k in 5 6; do echo "$n $k"; done; done | xargs -P 2 -n 2 sh -c 'timeout 900 scripts/solve_free.sh $0 $1 || echo "$0 $1 TIMEOUT"' > logs/validate_mid.log 2>&1
