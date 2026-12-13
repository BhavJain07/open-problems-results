#!/usr/bin/env python3
import sys, itertools
sys.path.insert(0, 'results/all-even/audit')
from fresh_check import *

PRIMES = [2147483647, 1000000007]

def group_T():
    g = []
    for perm in [(0,1,2),(1,2,0),(2,0,1)]:
        for s in [(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)]:
            g.append((perm, s))
    return g
def group_Td():
    g = []
    for perm in itertools.permutations(range(3)):
        for s in [(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)]:
            g.append((perm, s))
    return g
def act(gl, p):
    perm, s = gl
    return tuple(s[i] * p[perm[i]] for i in range(3))
def invariant(S, G):
    SS = set(S)
    return all(act(g, p) in SS for g in G for p in S)

def report(path, planar_path=None):
    S = load(path)
    print('==', path)
    print('n =', len(S), 'distinct =', len(set(S)), 'max|coord| =', max(abs(c) for p in S for c in p))
    ok, lc, odd = is_line_all_even(S)
    ks = list(lc.values())
    print('line-all-even:', ok, '| secant dirs:', len(lc), '| line counts in [%d,%d]' % (min(ks), max(ks)), '| odd:', len(odd))
    print('affine rank:', affine_rank(S))
    print('T-inv:', invariant(S, group_T()), 'Td-inv:', invariant(S, group_Td()),
          'centrally sym:', set((-a,-b,-c) for a,b,c in S) == set(S))
    print('m_S(e1), m_S(e2), m_S(e3):', [plane_count(S, u) for u in [(1,0,0),(0,1,0),(0,0,1)]])
    print('min line count direction(s):', [v for v,k in lc.items() if k == min(ks)][:6])
    # generic projection
    A = [(x + 101*z, y + 10202*z) for x, y, z in S]
    Z = [z for x, y, z in S]
    print('pi injective:', len(set(A)) == len(A))
    pae, lcA = planar_all_even(A)
    print('planar A all-even:', pae, '| planar secant dirs:', len(lcA), '(3D:', len(lc), ')')
    rows, cls = admissible_rows(A)
    n = len(A)
    basis = [[1]*n, [a[0] for a in A], [a[1] for a in A], Z]
    print('1,x,y,z admissible (exact):', [check_height_vector(rows, b) for b in basis])
    print('rank{1,x,y,z} over Q:', affine_rank([tuple(b[i] for b in basis[1:]) for i in range(n)]) + 1,
          '(=4 means z non-affine)')
    for p in PRIMES:
        r = rank_mod_p(rows, n, p)
        print('  p=%d: rows=%d rank=%d nullity=%d' % (p, len(rows), r, n - r))
    if planar_path:
        P = [tuple(r) for r in load(planar_path)]
        P2 = set((a, b, c) for a, b, c in P)
        print('matches', planar_path.split('/')[-1], ':', P2 == set((a[0], a[1], z) for a, z in zip(A, Z)))
    return S, lc

if __name__ == '__main__':
    base = 'results/all-even/'
    S, lc = report(base + 'results/lae_T_164.txt', base + 'results/planar_nonrigid_164.txt')
    print('all-even 3D test (164):', is_all_even_3d(S, lc))
    report(base + 'results/lae_T_180.txt')
    S3, lc3 = report(base + 'dl/byigitt/points.txt', base + 'results/planar_nonrigid_316.txt')
