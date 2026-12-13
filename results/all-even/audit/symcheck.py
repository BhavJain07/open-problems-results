"""Stabiliser of the 164/180/316 sets in O_h (48 signed permutations) and T-orbit structure."""
import sys, itertools
sys.path.insert(0, 'results/all-even/audit')
from fresh_check import load
base = 'results/all-even/'
def oh():
    for perm in itertools.permutations(range(3)):
        for s in itertools.product((1, -1), repeat=3):
            yield perm, s
def act(g, p):
    perm, s = g
    return tuple(s[i] * p[perm[i]] for i in range(3))
def det(g):
    perm, s = g
    sgn = 1
    for i in range(3):
        for j in range(i + 1, 3):
            if perm[i] > perm[j]: sgn = -sgn
    return sgn * s[0] * s[1] * s[2]
T = [((0,1,2),s) for s in [(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)]] + \
    [((1,2,0),s) for s in [(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)]] + \
    [((2,0,1),s) for s in [(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)]]
assert all(det(g) == 1 for g in T)
for f in ['results/lae_T_164.txt', 'results/lae_T_180.txt', 'dl/byigitt/points.txt']:
    S = set(load(base + f))
    stab = [g for g in oh() if {act(g, p) for p in S} == S]
    print(f, '|S|=', len(S), 'stabiliser in O_h: order', len(stab), 'improper elements:', sum(det(g) == -1 for g in stab),
          'centroid:', tuple(sum(p[i] for p in S) for i in range(3)))
S = set(load(base + 'results/lae_T_164.txt'))
reps = [(4,4,-1),(4,2,-3),(4,2,-1),(4,1,-2),(4,1,0),(4,1,2),(4,0,3),(3,3,-3),(3,3,1),(3,2,0),(3,2,2),(3,1,-1),(2,2,-1),(2,0,1),(1,1,1)]
orbs = [frozenset(act(g, r) for g in T) for r in reps]
U = set().union(*orbs)
print('orbit sizes:', [len(o) for o in orbs], 'disjoint:', sum(len(o) for o in orbs) == len(U), 'union == S164:', U == S)
