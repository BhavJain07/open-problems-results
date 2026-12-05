#!/bin/bash
# order-8 random-sample coverage of the round-3 criteria (lfc3), one stratum per line
cd "$(dirname "$0")/.."
for args in "5 3 200000" "4 4 50000" "4 3 50000" "6 2 20000" "5 2 20000" "3 3 5000" "3 4 2000" "3 5 1000"; do
  set -- $args
  printf "[a=%s s=%s] " $1 $2
  SHOWRES=1 timeout 100 ./lfc3 rand 8 $1 $2 $3 11 || echo "TIMEOUT/ERR"
done
