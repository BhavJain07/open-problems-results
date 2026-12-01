#!/bin/bash
# usage: certify.sh <fib.py args...>   re-solve with cadical emitting DRAT, verify with drat-trim
cd "$(dirname "$0")/.."
tag=$(echo "$*" | tr ' ,' '__' | tr -d '-')
cnf=/tmp/etp677_cert_$tag.cnf; prf=/tmp/etp677_cert_$tag.drat
out=$(python3 src/fib.py "$@" --cnf $cnf --proof $prf --keep)
h=$(shasum -a 256 $cnf | cut -c1-16)
if echo "$out" | grep -q "status=UNSATISFIABLE"; then
  v=$(tools/drat-trim $cnf $prf -t 3000 2>&1 | tr "\r" "\n" | grep -aE "^s " | head -1)
else v="(not unsat)"; fi
sz=$(ls -la $prf 2>/dev/null | awk '{print $5}')
echo "CERT args=[$*] cnf_sha256_16=$h proof_bytes=$sz drat-trim: $v :: $out"
rm -f $cnf $prf
