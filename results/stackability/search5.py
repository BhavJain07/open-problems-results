#!/usr/bin/env python3
"""Run SA over many torus shapes for each undecided 5-letter word; report best ratio vs 3*C1."""
import subprocess, sys
from fractions import Fraction as Fr
from words5 import classes, C1, cls, KNOWN_STACK, KNOWN_NOT

ks = {cls(w) for w in KNOWN_STACK} | {cls(w) for w in KNOWN_NOT}
und = [c for c in classes() if c not in ks]
if len(sys.argv) > 1:
    und = sys.argv[1].split(',')
maxn = int(sys.argv[2]) if len(sys.argv) > 2 else 12
iters = sys.argv[3] if len(sys.argv) > 3 else '300000'
for w in und:
    tgt = 3 * C1(w)
    best = (Fr(0), None, None)
    for a in range(1, maxn + 1):
        for b in range(a, maxn + 1):
            if a * b < 4:
                continue
            out = subprocess.run(['nice', '-n', '10', './sa', w, '2', str(a), str(b), iters, '2', str(a * 100 + b)],
                                 capture_output=True, text=True).stdout.split('\n')
            cnt = int(out[0].split('best=')[1].split('/')[0])
            r = Fr(cnt, a * b)
            if r > best[0]:
                best = (r, (a, b), out[1:1 + a])
    flag = 'BEATS 3C1 -> NOT stackable' if best[0] > tgt else ''
    print(f'{w} 3C1={tgt} best={best[0]} ({float(best[0]):.4f}) at {best[1]} {flag}', flush=True)
    if best[0] > tgt:
        print('\n'.join(best[2]), flush=True)
