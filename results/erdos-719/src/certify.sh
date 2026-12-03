#!/bin/bash
# certify.sh n m k [k4max] [cutfile]
# Regenerate the CNF independently (mkcert2.py), solve with CaDiCaL writing an LRAT proof into a FIFO,
# and stream-check it with lrat-check (drat-trim suite) while hashing it with tee|shasum.
# No proof is stored on disk; only the CNF, the proof sha256 and the check log (cert/CERTLOG.txt).
D=results/erdos-719
TL=results/five-sages/tools
LC=results/erdos-85/tools/drat-trim/lrat-check
n=$1; m=$2; k=$3; cap=${4:--1}; cf=${5:-$D/results/thr/n${n}_m${m}_k$k.txt}
b=$D/cert/thr_n${n}_m${m}_k${k}_cap$cap
python3 -I $D/src/mkcert2.py $n $m $k $cf $b.cnf $cap || exit 1
T=$(mktemp -d /tmp/e719cert.XXXX); mkfifo $T/p.lrat $T/h.lrat
( shasum -a 256 < $T/h.lrat | cut -c1-64 > $T/sha ) &
( tee $T/h.lrat < $T/p.lrat | $LC $b.cnf /dev/stdin > $T/check.out 2>&1 ) &
t0=$(date +%s)
$TL/cadical -q --lrat=true --binary=false $b.cnf $T/p.lrat > $T/solve.out 2>&1
wait
s=$(grep "^s " $T/solve.out); c=$(grep -E "VERIFIED|FAIL|ERROR" $T/check.out | head -1)
echo "n=$n m=$m k=$k k4max=$cap | cadical: $s | lrat-check(stream): $c | proof_sha256=$(cat $T/sha) | $(( $(date +%s) - t0 ))s | cnf_sha256=$(shasum -a 256 < $b.cnf | cut -c1-64)" | tee -a $D/cert/CERTLOG.txt
rm -rf $T
