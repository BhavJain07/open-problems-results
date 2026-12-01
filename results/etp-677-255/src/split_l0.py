#!/usr/bin/env python3
"""Exhaustive counterexample search (677 and not 255) at size n, split by the cycle type of L_0
where 0 is a point where 255 fails.  Relabelling: L_0 = consecutive cycles, first cycle contains 0.
Every 677 magma with a 255-failure at some point is isomorphic to one covered by some case."""
import sys, subprocess, os, time
D = os.path.dirname(os.path.abspath(__file__))
n = int(sys.argv[1]); tl = sys.argv[2] if len(sys.argv) > 2 else '0'

def partitions(m, maxp=None):
    if maxp is None: maxp = m
    if m == 0: yield []; return
    for p in range(min(m, maxp), 0, -1):
        for rest in partitions(m - p, p): yield [p] + rest

cases = []
for L1 in range(1, n + 1):
    for rest in partitions(n - L1):
        cases.append([L1] + sorted(rest))
print('n', n, 'cases', len(cases), flush=True)
skip = set()
if len(sys.argv) > 3:  # resume: skip cases already EXHAUSTED in a previous log
    for l in open(sys.argv[3]):
        if ' DONE ' in l and 'EXHAUSTED' in l and 'models=0' in l: skip.add(l.split()[0])
tot = time.time(); bad = 0
for c in cases:
    if ','.join(map(str, c)) in skip: continue
    t = time.time()
    out = subprocess.run([os.path.join(D, 'go.sh'), '1', tl, '--n', str(n), '--fail', '0', '--row0', ','.join(map(str, c))],
                         capture_output=True, text=True).stdout
    last = [l for l in out.splitlines() if l.startswith('DONE')][-1]
    if 'EXHAUSTED' not in last or 'models=0' not in last: bad += 1
    print(','.join(map(str, c)), last, flush=True)
    if 'MODEL' in out: print(out, flush=True)
print('TOTAL n=%d cases=%d non_exhausted_or_model=%d time=%.1f' % (n, len(cases), bad, time.time() - tot), flush=True)
