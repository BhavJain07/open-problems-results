#!/bin/bash
# usage: solve_free.sh n k  -> prints SAT/UNSAT
D=$(dirname $0)/..; PY=$D/tools/venv/bin/python
f=$(mktemp /tmp/e85.XXXX); $PY $D/scripts/gen.py $1 $2 --lex0 -o $f.cnf
$D/tools/kissat/build/kissat -q $f.cnf > $f.out; r=$?
if [ $r = 10 ]; then python3 $D/scripts/model2graph.py $1 $f.out > $f.g; echo "$1 $2 SAT $(python3 $D/scripts/verify.py $f.g)"; elif [ $r = 20 ]; then echo "$1 $2 UNSAT"; else echo "$1 $2 ?"; fi
rm -f $f $f.cnf $f.out $f.g
