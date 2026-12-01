#!/bin/bash
# dratpath.sh M I : second, independent path only (kissat DRAT -> drat-trim), for tree I on M vertices.
M=$1; I=$2
D=$(cd "$(dirname "$0")/.." && pwd); T=$D/tools; W=$D/runs/m$M
CNF=$W/dfull_t$I.cnf; AV=$W/t$I.avoid
NB=$(grep -v '^[cp]' $D/runs/base$M.cnf | wc -l | tr -d ' ')
NA=$(grep -v '^c' $AV | wc -l | tr -d ' ')
NV=$(grep '^p' $D/runs/base$M.cnf | awk '{print $3}')
{ echo "p cnf $NV $((NB+NA))"; grep -v '^[cp]' $D/runs/base$M.cnf; grep -v '^c' $AV | sed 's/ *m .*//' ; } > $CNF
CH=$(shasum -a 256 $CNF | cut -d' ' -f1)
S2=$( { /usr/bin/time -p $T/kissat/build/kissat -q $CNF $W/d$I.drat ; } 2>&1 | grep -E '^s |^real' | tr '\n' ' ')
DS=$(stat -f %z $W/d$I.drat)
C2=$( { /usr/bin/time -p $T/drat-trim/drat-trim $CNF $W/d$I.drat -t ${DT_TLIM:-3600} ; } 2>&1 | tr '\r' '\n' | grep -E '^s |TIMEOUT|imeout|rror|^real' | tr '\n' ' ')
rm -f $W/d$I.drat $CNF
echo "{\"m\":$M,\"tree\":$I,\"cnf_sha256\":\"$CH\",\"kissat\":\"$S2\",\"drat_bytes\":$DS,\"drat_trim\":\"$C2\"}"
