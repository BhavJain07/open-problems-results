#!/bin/bash
# Full order-8 split-class certification, both certifiers, niced, 4 jobs at a time.
cd $(dirname $0)/..
echo "$(date) start"
{ echo "4 4"; for r in 0 1 2 3 4 5 6 7; do echo "5 3 $r 8"; done; } | xargs -P 4 -L 1 nice -n 15 run8/check_stratum.sh
echo "$(date) ALL DONE"
