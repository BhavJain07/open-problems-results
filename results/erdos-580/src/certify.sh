#!/bin/bash
# certify.sh M I : build full CNF for tree I on M vertices from base + CEGAR
# clauses, check clauses independently, prove UNSAT with CaDiCaL (LRAT, checked
# by cake_lpr) and with kissat (DRAT, checked by drat-trim). Deletes proofs,
# records hashes in runs/cert_m$M.jsonl.
M=$1; I=$2
D=$(cd "$(dirname "$0")/.." && pwd); T=$D/tools; W=$D/runs/m$M
E=$(grep "^$I " $D/runs/trees$M.txt | cut -d' ' -f2-)
CNF=$W/full_t$I.cnf; AV=$W/t$I.avoid
# disk safety: cap any single file this script (or its solvers) writes at half of (free - 2 GB)
FREEK=$(df -k $D | tail -1 | awk '{print $4}'); ulimit -f $(( (FREEK - 2000000)/2 > 200000 ? (FREEK - 2000000)/2 : 200000 ))  # KB units
NB=$(grep -v '^c' $D/runs/base$M.cnf | grep -v '^p' | wc -l | tr -d ' ')
NA=$(grep -v '^c' $AV | wc -l | tr -d ' ')
NV=$(grep '^p' $D/runs/base$M.cnf | awk '{print $3}')
{ echo "p cnf $NV $((NB+NA))"; grep -v '^[cp]' $D/runs/base$M.cnf; grep -v '^c' $AV | sed 's/ *m .*//' ; } > $CNF
CHK=$($T/venv/bin/python $D/src/check_avoid.py $M "$E" $CNF $AV 2>&1 | tail -1)
S1=$( { /usr/bin/time -p $T/cadical/build/cadical -q --lrat=true --binary=true $CNF $W/p$I.lrat ; } 2>&1 | grep -E '^s |^real' | tr '\n' ' ')
LS=$(stat -f %z $W/p$I.lrat); LH=$(shasum -a 256 $W/p$I.lrat | cut -c1-16)
C1=$( { /usr/bin/time -p $T/cake_lpr/cake_lpr --CML_HEAP_SIZE=${CAKE_HEAP:-1200} $CNF $W/p$I.lrat ; } 2>&1 | grep -E '^s |^real|rror' | tr '\n' ' ')
rm -f $W/p$I.lrat
S2=$( { /usr/bin/time -p $T/kissat/build/kissat -q $CNF $W/p$I.drat ; } 2>&1 | grep -E '^s |^real' | tr '\n' ' ')
C2=$( { /usr/bin/time -p $T/drat-trim/drat-trim $CNF $W/p$I.drat -t ${DT_TLIM:-1800} ; } 2>&1 | tr '\r' '\n' | grep -E '^s |TIMEOUT|imeout|rror|^real' | tr '\n' ' ')
DS=$(stat -f %z $W/p$I.drat)
rm -f $W/p$I.drat
CH=$(shasum -a 256 $CNF | cut -d' ' -f1); AH=$(shasum -a 256 $AV | cut -d' ' -f1)
echo "{\"m\":$M,\"tree\":$I,\"edges\":\"$E\",\"cnf_sha256\":\"$CH\",\"avoid_sha256\":\"$AH\",\"clauses\":$((NB+NA)),\"avoid\":$NA,\"check_avoid\":\"$CHK\",\"cadical\":\"$S1\",\"lrat_bytes\":$LS,\"lrat_sha256_16\":\"$LH\",\"cake_lpr\":\"$C1\",\"kissat\":\"$S2\",\"drat_bytes\":$DS,\"drat_trim\":\"$C2\"}"
rm -f $CNF
