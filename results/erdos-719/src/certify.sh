#!/bin/bash
# certify.sh n m k [k4max] [cutfile] : regenerate CNF independently, solve with CaDiCaL (LRAT), check with cake_lpr
D=results/erdos-719; TL=results/five-sages/tools
n=$1; m=$2; k=$3; cap=${4:--1}; cf=${5:-$D/results/thr/n${n}_m${m}_k$k.txt}; b=$D/cert/thr_n${n}_m${m}_k${k}_cap$cap
python3 -I $D/src/mkcert2.py $n $m $k $cf $b.cnf $cap || exit 1
s=$( { /usr/bin/time -p $TL/cadical -q --lrat=true --binary=false $b.cnf $b.lrat; } 2>&1 | grep -E "^s |^real" | tr '\n' ' ')
c=$( { /usr/bin/time -p $TL/cake_lpr $b.cnf $b.lrat; } 2>&1 | grep -E "^s |^real" | tr '\n' ' ')
sz=$(stat -f %z $b.lrat)
echo "n=$n m=$m k=$k k4max=$cap | cadical: $s | cake_lpr: $c | lrat_bytes=$sz" | tee -a $D/cert/CERTLOG.txt
# keep CNF (small), compress proof
gzip -f $b.lrat
