#!/bin/bash
# todo.sh M : trees on M vertices without a fully verified row in runs/cert_m<M>.jsonl
# (check_avoid OK + cake_lpr VERIFIED UNSAT + drat-trim s VERIFIED), hardest (lowest index) last.
# The path P_M (the unique tree with max degree <= 2) is excluded: it is covered by
# Bazgan-Li-Wozniak 2000, Thm 4 (see WRITEUP.md).
M=$1; D=$(cd "$(dirname "$0")/.." && pwd)
python3 - $M $D <<'PY'
import sys, json, os, collections
M, D = sys.argv[1], sys.argv[2]
ok = set()
f = f'{D}/runs/cert_m{M}.jsonl'
if os.path.exists(f):
    for l in open(f):
        d = json.loads(l)
        if d['check_avoid'].startswith('OK') and 'VERIFIED UNSAT' in d['cake_lpr'] and d['drat_trim'].startswith('s VERIFIED'):
            ok.add(d['tree'])
ids, path = [], set()
for l in open(f'{D}/runs/trees{M}.txt'):
    p = l.split(); ids.append(int(p[0])); deg = collections.Counter()
    for e in p[1:]: deg.update(e.split('-'))
    if max(deg.values()) <= 2: path.add(int(p[0]))
assert len(path) == 1
for i in sorted(set(ids) - ok - path, reverse=True):
    print(i)
PY
