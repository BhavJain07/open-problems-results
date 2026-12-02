#!/bin/bash
# one DRAT-certified run: g49_prove_one.sh mvec
cd $(dirname $0)/..
m=$1; mkdir -p results/cert49; grep -q "^$m " results/cert49/results.txt 2>/dev/null && exit 0
T=$(mktemp -d /tmp/e85q.XXXX)
tools/venv/bin/python scripts/gen49.py --mvec $m --sym -o $T/f.cnf 2>/dev/null
ch=$(shasum -a 256 $T/f.cnf | cut -c1-64)
s=$(date +%s); tools/kissat/build/kissat -q $T/f.cnf $T/p.drat > /dev/null; r=$?; e=$(( $(date +%s)-s ))
if [ $r = 20 ]; then
  sz=$(du -k $T/p.drat | cut -f1); ph=$(shasum -a 256 $T/p.drat | cut -c1-64)
  s=$(date +%s); v=$(tools/drat-trim/drat-trim $T/f.cnf $T/p.drat -t 50000 | tr -d "\r" | grep "^s "); c=$(( $(date +%s)-s ))
  echo "$m exit=$r solve=${e}s cnf_sha256=$ch proof=${sz}KB proof_sha256=$ph check=${c}s $v" >> results/cert49/results.txt
else
  echo "$m exit=$r solve=${e}s cnf_sha256=$ch NO-PROOF" >> results/cert49/results.txt
fi
rm -rf $T
