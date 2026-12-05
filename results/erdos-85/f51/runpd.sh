#!/bin/bash
# usage: runpd.sh q kind n k [timeout]
mkdir -p tmp; P=../tools/venv/bin/python; K=../tools/kissat/build/kissat
q=$1; kd=$2; n=$3; k=$4; to=${5:-100}
f=tmp/pd_${q}${kd}_${n}_${k}
$P polar_delete.py $q $kd $n $k -o $f.cnf 2>/dev/null
s=$(date +%s); timeout $to nice $K -q $f.cnf > $f.out; r=$?
echo "q=$q $kd n=$n k=$k exit=$r $(( $(date +%s)-s ))s"
if [ $r = 10 ]; then $P polar_delete.py $q $kd $n $k -o $f.graph --decode $f.out; fi
