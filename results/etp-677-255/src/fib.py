#!/usr/bin/env python3
"""Fibred search: 677 magmas M on G x S (|S| = k) such that the projection M -> G is a homomorphism
onto a fixed base 677 magma G (i.e. M has a congruence with all classes of size k and quotient G),
with Eq255 failing at the point (g0, 0).  Optional: an automorphism of M lifting a base automorphism
x -> lam*x (acting trivially on the fibre coordinate).
"""
import sys, os, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen
from check import check677, check255
from run1 import solve

BASES = {
    # name: (p, alpha, beta, c) for x*y = alpha x + beta y + c over Z/p
    'F7a': (7, 4, 3, 0),   # non-idempotent, x*x = 0
    'F7b': (7, 4, 1, 0),   # non-idempotent
    'Z9': (9, 1, 3, 0),    # x*y = x + 3y mod 9, non-idempotent
    'F5': (5, 2, 4, 0),    # idempotent (fibre over idempotent reduces to smaller counterexample)
    'F31': (31, 5, -4, 1), # Tao's translation-invariant non-idempotent model 5x-4y+1 mod 31
}

def base_table(name):
    p, a, b, c = BASES[name]
    return [[(a * x + b * y + c) % p for y in range(p)] for x in range(p)]

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('base')
    ap.add_argument('k', type=int)
    ap.add_argument('--g0', type=int, default=0)
    ap.add_argument('--s0', type=int, default=0)
    ap.add_argument('--lam', type=int, default=None, help='lift automorphism x->lam*x of the base')
    ap.add_argument('--nofail', action='store_true')
    ap.add_argument('--trans', action='store_true', help='impose automorphism lifting base translation g->g+1')
    ap.add_argument('--hol', default=None, help='cycle type of holonomy rho on the fibre (default identity)')
    ap.add_argument('--fix0', default=None, help='fix the fibre over idempotent 0 to this base table (e.g. F5)')
    ap.add_argument('--solver', default='cadical')
    ap.add_argument('--timeout', type=int, default=None)
    ap.add_argument('--cnf', default=None)
    ap.add_argument('--proof', default=None)
    ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()
    G = base_table(a.base)
    p = len(G)
    assert check677(G)
    k = a.k
    n = p * k
    F0 = base_table(a.fix0) if a.fix0 else None
    assert F0 is None or (len(F0) == k and G[0][0] == 0)
    def dom(x, y, z):
        if z // k != G[x // k][y // k]:
            return False
        if F0 is not None and x // k == 0 and y // k == 0:
            return z % k == F0[x % k][y % k]
        return True
    sigma = None
    if a.lam is not None:
        assert all(G[(a.lam * x) % p][(a.lam * y) % p] == (a.lam * G[x][y]) % p for x in range(p) for y in range(p))
        sigma = [((a.lam * (v // k)) % p) * k + v % k for v in range(n)]
    if a.trans:
        assert all(G[(x + 1) % p][(y + 1) % p] == (G[x][y] + 1) % p for x in range(p) for y in range(p))
        rho = gen.cycle_perm(k, [int(v) for v in a.hol.split(',')]) if a.hol else list(range(k))
        sigma = [((v // k + 1) % p) * k + (v % k if v // k != p - 1 else rho[v % k]) for v in range(n)]
    fail = None if a.nofail else a.g0 * k + a.s0
    t0 = time.time()
    E = gen.build(n, sigma, fail, None, dom=dom)
    tb = time.time() - t0
    cnf = a.cnf or '/tmp/etp677_fib_%s_%d_%d_%s_%s_%s.cnf' % (a.base, k, a.g0, a.lam, a.trans, a.hol)
    st, model, dt = solve(E, cnf, a.solver, a.timeout, a.proof)
    msg = 'FIB base=%s k=%d n=%d g0=%d lam=%s trans=%s hol=%s fail=%s vars=%d clauses=%d build=%.1fs solve=%.1fs status=%s' % (
        a.base, k, n, a.g0, a.lam, a.trans, a.hol, fail, E.nv, len(E.clauses), tb, dt, st)
    if st == 'SATISFIABLE':
        T = gen.decode(E, model)
        f = check255(T)
        msg += ' check677=%s fails255_at=%s' % (check677(T), f)
        if f:
            fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results',
                              'COUNTEREXAMPLE_n%d_%d.txt' % (n, int(time.time())))
            open(fn, 'w').write('\n'.join(' '.join(map(str, r)) for r in T) + '\n')
            msg += ' SAVED ' + fn
    if os.path.exists(cnf) and not a.keep:
        os.remove(cnf)
    print(msg, flush=True)
