#!/bin/bash
# Cube-and-conquer with streamed LRAT checking.
# usage: run_cubes.sh n D [genflags...]
# Cubes = position (a0,b0) of the row-0 point, ALL n^2 of them (coverage follows from the
# exactly-one constraints on row 0 in the base CNF).  Each cube CNF = base CNF + 2 unit clauses.
# cadical streams binary LRAT through a FIFO into cake_lpr; nothing is stored on disk.
cd "$(dirname "$0")/.."
T=../five-sages/tools
n=$1; D=$2; shift 2; FLAGS="$*"
tag="n${n}_D${D}$(echo "$FLAGS" | tr -d ' -')"
W=work/$tag; mkdir -p $W
LOG=logs/cubes_$tag.log; touch $LOG
python3 scripts/gen3.py $n $D $FLAGS -o $W/base.cnf 2>> $LOG
basehash=$(shasum -a 256 $W/base.cnf | cut -c1-16)
echo "# base $W/base.cnf sha256/16=$basehash flags=$FLAGS" >> $LOG
nv=$(grep '^p cnf' $W/base.cnf | awk '{print $3}'); nc=$(grep '^p cnf' $W/base.cnf | awk '{print $4}')
for a in $(seq 0 $((n-1))); do for b in $(seq 0 $((n-1))); do
  if grep -q "^cube $a $b " $LOG; then continue; fi
  X=$((1 + a)); Y=$((1 + n*n + b))   # X(0,a), Y(0,b) in gen3 numbering
  C=$W/cube.cnf
  { echo "p cnf $nv $((nc+2))"; grep -v '^[pc]' $W/base.cnf; echo "$X 0"; echo "$Y 0"; } > $C
  rm -f $W/lrat.fifo; mkfifo $W/lrat.fifo
  t0=$(date +%s)
  nice -n 10 $T/cake_lpr $C $W/lrat.fifo > $W/cake.out 2>&1 &
  cp=$!
  /usr/bin/time -p nice -n 10 $T/cadical -q --lrat --binary=true $C $W/lrat.fifo > $W/cad.out 2> $W/cad.time
  wait $cp
  res=$(grep '^s' $W/cad.out | head -1); chk=$(grep -o 's VERIFIED UNSAT' $W/cake.out | head -1)
  ut=$(grep user $W/cad.time | awk '{print $2}')
  echo "cube $a $b | $res | cake: ${chk:-FAIL $(tail -1 $W/cake.out)} | cadical_user=${ut}s wall=$(( $(date +%s)-t0 ))s" >> $LOG
  if [ "$res" = "s SATISFIABLE" ]; then python3 scripts/decode2.py $n $W/cad.out > witnesses/sat_${tag}_cube${a}_${b}.txt; fi
done; done
rm -f $W/lrat.fifo $W/cube.cnf
echo "# DONE" >> $LOG
