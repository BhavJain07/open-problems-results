#!/bin/bash
# certify one s=1 m-vector case with adapt.py (CaDiCaL + streamed LRAT check); root = whole case
cd $(dirname $0)/..
m=$1; D=results/cert49/$m
[ -f $D/adapt/nodes.txt ] && grep -q "^DONE" $D/adapt/nodes.txt && exit 0
mkdir -p $D; echo " 0" > $D/root.txt
tools/venv/bin/python scripts/gen49.py --mvec $m --sym -o /tmp/e85k_$m.cnf 2>/dev/null
shasum -a 256 /tmp/e85k_$m.cnf | cut -c1-64 > $D/cnf_sha256.txt
tools/venv/bin/python scripts/adapt.py /tmp/e85k_$m.cnf $D/root.txt $D/adapt --workers 1 --tl ${2:-900} --depth 8
rm -f /tmp/e85k_$m.cnf
