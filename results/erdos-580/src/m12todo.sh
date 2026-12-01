#!/bin/bash
# list trees on M vertices with no verified (cake_lpr + drat-trim + check_avoid) row yet, hardest last
M=$1; D=$(cd "$(dirname "$0")/.." && pwd)
python3 - $M $D <<'PY'
import sys, json, os
M, D = sys.argv[1], sys.argv[2]
ok = set()
f = f'{D}/runs/cert_m{M}.jsonl'
if os.path.exists(f):
    for l in open(f):
        d = json.loads(l)
        if d['check_avoid'].startswith('OK') and 'VERIFIED UNSAT' in d['cake_lpr'] and d['drat_trim'].startswith('s VERIFIED'):
            ok.add(d['tree'])
ids = [int(l.split()[0]) for l in open(f'{D}/runs/trees{M}.txt')]
for i in sorted(set(ids) - ok - {0}, reverse=True):
    print(i)
PY
