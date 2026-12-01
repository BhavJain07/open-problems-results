#!/usr/bin/env python3
"""Encoding soundness test: take a KNOWN 677 magma lying in a search class and check that the intended
assignment (M from the table, P(y,x,b) iff (y*x)*y=b, Q(y,x,c) iff x*P=c) satisfies every clause the
encoder emits for that class (streamed; nothing stored).  If the encoder wrongly excluded valid models,
some clause would be violated.
usage: encode_check.py BASE k [--trans] [--lam L]   (table = BASE x F_k product, k in {5,7})
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen
from fib import base_table
from check import check677

if __name__ == '__main__':
    base, k = sys.argv[1], int(sys.argv[2])
    G = base_table(base); p = len(G); F = base_table('F5') if k == 5 else base_table('F7')
    assert len(F) == k
    n = p * k
    T = [[G[x // k][y // k] * k + F[x % k][y % k] for y in range(n)] for x in range(n)]
    dom = lambda x, y, z: z // k == G[x // k][y // k]
    sigma = [((v // k + 1) % p) * k + v % k for v in range(n)] if '--trans' in sys.argv else None
    if '--lam' in sys.argv:
        lam = int(sys.argv[sys.argv.index('--lam') + 1])
        sigma = [((lam * (v // k)) % p) * k + v % k for v in range(n)]
    gen2 = gen
    viol = [0]; cnt = [0]; truth = {}
    E0 = gen2.Enc(n, sigma, dom)
    for x in range(n):
        for y in range(n):
            truth[E0.lit(E0.Mv, x, y, T[x][y])] = True
            b = T[T[y][x]][y]; c = T[x][b]
            truth[E0.lit(E0.Pv, y, x, b)] = True; truth[E0.lit(E0.Qv, y, x, c)] = True
    assert False not in truth
    def add(self, lits):
        cnt[0] += 1
        for l in lits:
            if l is True: return
            if l is False: continue
            if isinstance(l, tuple):
                v = l[1]
                if v is False: return
                if v is True: continue
                if not truth.get(v, False): return
            elif l < 0:
                if not truth.get(-l, False): return
            elif truth.get(l, False): return
        viol[0] += 1
        if viol[0] < 5: print('VIOLATED', lits)
    gen2.Enc.add = add
    gen2.build(n, sigma, None, None, dom=dom)
    print('encode_check base=%s k=%d n=%d trans=%s clauses=%d violated=%d' % (base, k, n, sigma is not None, cnt[0], viol[0]))
