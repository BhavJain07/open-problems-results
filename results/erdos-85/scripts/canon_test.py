#!/usr/bin/env python3
"""Soundness test of the symmetry breaking (S1)-(S5) in gen.py --mode rigid --symbreak.

For random graphs G satisfying the rigid structure (found by SAT on relaxed instances
WITHOUT symmetry breaking), apply the canonicalisation procedure from the WRITEUP
(only block-pair permutations and within-block relabellings, which preserve the fixed
structure), then check that the relabelled graph satisfies the symmetry-broken CNF
(including the relaxed degree constraints) by unit-propagating all adjacency variables.

usage: canon_test.py k relax trials
"""
import sys, random, itertools, subprocess, tempfile, os
from pysat.solvers import Cadical153
from pysat.formula import CNF

k, relax, trials = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
n = k * k; D = k + 1; bs = k - 2; nb = D
HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable

WEAK = ['--weaken'] if '--weaken' in sys.argv else []
def gen(extra_args, path):
    subprocess.check_call([PY, os.path.join(HERE, 'gen.py'), str(n), str(k), '--mode', 'rigid',
                           '--relax', str(relax)] + WEAK + extra_args + ['-o', path])
CUBES = None
if '--cubes' in sys.argv:
    CUBES = [frozenset(int(t) for t in l.split()[:-1]) for l in open(sys.argv[sys.argv.index('--cubes') + 1]) if l[0] != 'c']

def var(i, j):
    if i > j: i, j = j, i
    return i * n - i * (i + 1) // 2 + (j - i - 1) + 1

tmp = tempfile.mkdtemp()
gen([], tmp + '/free.cnf'); gen(['--symbreak'], tmp + '/sb.cnf')
free = CNF(from_file=tmp + '/free.cnf'); sb = CNF(from_file=tmp + '/sb.cnf')
blocks0 = [list(range(D + 1 + b * bs, D + 1 + (b + 1) * bs)) for b in range(nb)]

def canonicalise(adj, sigma=None):
    # adj: set of frozenset edges. Returns relabelled edge set.
    E = lambda a, b: frozenset((a, b)) in adj
    blocks = [list(B) for B in blocks0]
    def m(B):  # max matching size inside block (internal edges form a matching)
        return sum(1 for p, q in itertools.combinations(B, 2) if E(p, q))
    # step 1: block-pair order: A_1 = a block with maximal internal matching
    best = max(range(nb), key=lambda b: m(blocks[b]))
    pair = best // 2
    order = [best, best ^ 1] + [b for b in range(nb) if b // 2 != pair]
    blocks = [blocks[b] for b in order]
    A1 = blocks[0]
    # step 2: relabel A_1 so its matching is a prefix of (0,1),(2,3)
    medges = [(p, q) for p, q in itertools.combinations(A1, 2) if E(p, q)]
    newA1 = []
    for p, q in medges: newA1 += [p, q]
    newA1 += [p for p in A1 if p not in newA1]
    if sigma is not None: newA1 = [newA1[sigma[s]] for s in range(bs)]
    blocks[0] = A1 = newA1
    # step 3: relabel A_j (j>=2) to put A_1-A_j edges on the diagonal
    def diag_relabel(ref, B):
        new = [None] * bs; used = set()
        for s, a in enumerate(ref):
            nb_ = [b for b in B if E(a, b)]
            assert len(nb_) <= 1
            if nb_: new[s] = nb_[0]; used.add(nb_[0])
        rest = [b for b in B if b not in used]
        for s in range(bs):
            if new[s] is None: new[s] = rest.pop()
        return new
    for j in range(2, nb):
        blocks[j] = diag_relabel(A1, blocks[j])
    # step 4: order pairs 2.. lexicographically (descending) by diagonal vectors
    dv = lambda B: tuple(1 if E(A1[s], B[s]) else 0 for s in range(bs))
    prs = []
    for j in range(2, nb, 2):
        P, Q = blocks[j], blocks[j + 1]
        if dv(P) < dv(Q): P, Q = Q, P
        prs.append((P, Q))
    prs.sort(key=lambda pq: dv(pq[0]) + dv(pq[1]), reverse=True)
    for t, (P, Q) in enumerate(prs):
        blocks[2 + 2 * t], blocks[3 + 2 * t] = P, Q
    # step 5: relabel A_2 to put A_2-A_3 edges on the diagonal
    blocks[1] = diag_relabel(blocks[2], blocks[1])
    # build vertex map: block b (new position) <- old vertex lists; u's follow blocks
    perm = {0: 0}
    for newb, B in enumerate(blocks):
        oldb = (B[0] - D - 1) // bs
        perm[oldb + 1] = newb + 1
        for s, w in enumerate(B):
            perm[w] = blocks0[newb][s]
    assert sorted(perm.values()) == list(range(n))
    return {frozenset((perm[a], perm[b])) for a, b in (tuple(e) for e in adj)}

ok = 0
for t in range(trials):
    s = Cadical153(bootstrap_with=free.clauses)
    # random diversification: random assumptions on a few H-H variables
    H = list(range(D + 1, n)); assum = []
    for _ in range(random.randint(0, 6)):
        a, b = random.sample(H, 2); assum.append(var(a, b) * random.choice([1, -1]))
    if not s.solve(assumptions=assum):
        s.delete(); continue
    model = set(l for l in s.get_model() if l > 0); s.delete()
    adj = {frozenset((i, j)) for i in range(n) for j in range(i + 1, n) if var(i, j) in model}
    sigmas = [None] if CUBES is None else list(itertools.permutations(range(bs)))
    res = False
    for sg in sigmas:
        cadj = canonicalise(adj, sg)
        units = [var(i, j) if frozenset((i, j)) in cadj else -var(i, j) for i in range(n) for j in range(i + 1, n)]
        if CUBES is not None:
            us = set(units)
            if not any(c <= us for c in CUBES): continue
        s2 = Cadical153(bootstrap_with=sb.clauses)
        res = s2.solve(assumptions=units); s2.delete()
        if res: break
    if not res:
        print('FAIL: canonical form violates symmetry breaking'); sys.exit(1)
    ok += 1
print('k=%d relax=%d: %d/%d canonicalised solutions satisfy the symmetry-broken CNF' % (k, relax, ok, trials))
