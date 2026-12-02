#!/bin/bash
# one discovery run: g49_one.sh mvec timelimit
cd $(dirname $0)/..
m=$1; [ -f results/g49/$m.out ] && exit 0
tools/venv/bin/python scripts/gen49.py --mvec $m --sym -o /tmp/e85g49_$m.cnf 2>/dev/null
s=$(date +%s); tools/kissat/build/kissat -q --time=$2 /tmp/e85g49_$m.cnf > results/g49/$m.out; r=$?
echo "exit $r $(( $(date +%s)-s ))s" >> results/g49/$m.out; rm -f /tmp/e85g49_$m.cnf
