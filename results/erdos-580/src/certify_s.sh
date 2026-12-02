#!/bin/bash
# certify_s.sh M I : streaming variant of certify.sh (used from m = 13 on).
# Same checks as certify.sh, but nothing large touches the disk:
#   - the full CNF (base + avoidance clauses from t<I>.avoid.gz) is regenerated on the fly for
#     every consumer via process substitution;
#   - CaDiCaL writes binary LRAT into a FIFO that is tee'd into cake_lpr (and hashed/counted);
#   - kissat writes binary DRAT into a FIFO that is tee'd into drat-trim's stdin (-i: binary).
# One JSON row is printed: hashes of CNF, avoid file, LRAT and DRAT streams, checker verdicts,
# timings, the CEGAR batch size K and the sha256 of the cegar binary that produced the clauses.
M=$1; I=$2
D=$(cd "$(dirname "$0")/.." && pwd); T=$D/tools; W=$D/runs/m$M
E=$(grep "^$I " $D/runs/trees$M.txt | cut -d' ' -f2-)
AVZ=$W/t$I.avoid.gz
F=$(mktemp -d /tmp/e580cs.XXXXXX)
NB=$(grep -v '^[cp]' $D/runs/base$M.cnf | wc -l | tr -d ' ')
NA=$(gunzip -c $AVZ | grep -vc '^c')
NV=$(grep '^p' $D/runs/base$M.cnf | awk '{print $3}')
mkcnf() { echo "p cnf $NV $((NB+NA))"; grep -v '^[cp]' $D/runs/base$M.cnf; gunzip -c $AVZ | grep -v '^c' | sed 's/ *m .*//'; }
CH=$(mkcnf | shasum -a 256 | cut -d' ' -f1)
AH=$(gunzip -c $AVZ | shasum -a 256 | cut -d' ' -f1)
CHK=$($T/venv/bin/python $D/src/check_avoid.py $M "$E" <(mkcnf) <(gunzip -c $AVZ) 2>&1 | tail -1)

# --- path 1: CaDiCaL LRAT -> cake_lpr (streamed)
mkfifo $F/l1 $F/l2
( { /usr/bin/time -p $T/cadical/build/cadical -q --lrat=true --binary=true <(mkcnf) $F/l1 ; } > $F/s1 2>&1 ) &
SP=$!
( tee $F/l2 < $F/l1 | tee >(wc -c | tr -d ' ' > $F/lb) | shasum -a 256 | cut -c1-16 > $F/lh ) &
C1=$( { /usr/bin/time -p $T/cake_lpr/cake_lpr --CML_HEAP_SIZE=${CAKE_HEAP:-1000} <(mkcnf) $F/l2 ; } 2>&1 | grep -E '^s |^real|rror' | tr '\n' ' ')
kill $SP 2>/dev/null; wait
S1=$(grep -E '^s |^real' $F/s1 | tr '\n' ' '); sleep 1; LS=$(cat $F/lb); LH=$(cat $F/lh)

# --- path 2: kissat DRAT -> drat-trim (streamed via stdin, binary mode forced)
mkfifo $F/d1
( { /usr/bin/time -p $T/kissat/build/kissat -q <(mkcnf) $F/d1 ; } > $F/s2 2>&1 ) &
SP=$!
( tee >(wc -c | tr -d ' ' > $F/db) < $F/d1 | tee >(shasum -a 256 | cut -c1-16 > $F/dh) | { /usr/bin/time -p $T/drat-trim/drat-trim <(mkcnf) -i -t ${DT_TLIM:-7200} ; } > $F/c2 2>&1 )
C2=$(tr '\r' '\n' < $F/c2 | grep -E '^s |TIMEOUT|imeout|rror|^real' | tr '\n' ' ')
kill $SP 2>/dev/null; wait
S2=$(grep -E '^s |^real' $F/s2 | tr '\n' ' '); sleep 1; DS=$(cat $F/db); DH=$(cat $F/dh)

CG=$(shasum -a 256 $D/src/cegar | cut -c1-16)
echo "{\"m\":$M,\"tree\":$I,\"edges\":\"$E\",\"K\":${K:-0},\"cegar_sha256_16\":\"$CG\",\"cnf_sha256\":\"$CH\",\"avoid_sha256\":\"$AH\",\"clauses\":$((NB+NA)),\"avoid\":$NA,\"check_avoid\":\"$CHK\",\"cadical\":\"$S1\",\"lrat_bytes\":${LS:-0},\"lrat_sha256_16\":\"$LH\",\"cake_lpr\":\"$C1\",\"kissat\":\"$S2\",\"drat_bytes\":${DS:-0},\"drat_sha256_16\":\"$DH\",\"drat_trim\":\"$C2\"}"
rm -rf $F
