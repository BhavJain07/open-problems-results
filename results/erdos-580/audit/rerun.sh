#!/bin/bash
# rerun.sh M T... : rebuild CNF, hash vs record, CaDiCaL (fresh, binary DRAT) -> drat-trim; delete proof. One thread.
D=results/erdos-580; A=$D/audit; W=$A/tmp; TO=$D/tools
M=$1; shift
ulimit -f 2500000   # 2.5 GB cap per file (KB units)
for T in "$@"; do
  H=$($TO/venv/bin/python -I $A/buildcnf.py $M $T $W/f.cnf)
  S=$( { /usr/bin/time -p $TO/cadical/build/cadical -q --binary=true $W/f.cnf $W/p.drat ; } 2>&1 | grep -E '^s |^real' | tr '\n' ' ')
  PB=$(stat -f %z $W/p.drat 2>/dev/null)
  C=$( { /usr/bin/time -p $TO/drat-trim/drat-trim $W/f.cnf $W/p.drat -t 5000 ; } 2>&1 | tr '\r' '\n' | grep -E '^s |TIMEOUT|rror|^real' | tr '\n' ' ')
  rm -f $W/p.drat $W/f.cnf
  echo "{\"m\":$M,\"tree\":$T,\"cnf\":\"$H\",\"cadical\":\"$S\",\"drat_bytes\":${PB:-0},\"drat_trim\":\"$C\"}"
done
