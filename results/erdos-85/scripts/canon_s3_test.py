#!/usr/bin/env python3
"""AUDIT positive control for the s>=3 normalisation (gap G4 of AUDIT49_PLAN.md, step 9c).

Takes random solutions of the group-invariant relaxation
    gen.py 49 7 --mode rigid --slots --weaken            (no symmetry breaking)
in which a random H-vertex w is forced to have all 7 slots filled (so deg w = 8),
applies steps 1-5 of the proof of Lemma 49A in Python (only elements of the block-pair group P and
relabellings inside blocks), and checks that the relabelled graph satisfies
    gen.py 49 7 --mode rigid --symbreak --s3 --slots --weaken
(all adjacency variables given as assumptions; auxiliary variables free).  It also checks that the
relabelled graph satisfies one of the 26 cubes of results/cubes49_s3.txt, and counts how often the
graph BEFORE relabelling already satisfied the s3 formula (to show the test is not vacuous).
usage: canon_s3_test.py trials [seed] [skip-step: 4 or 5, mutation test, expected to FAIL]
"""
import sys, random, itertools, subprocess, tempfile, os
from pysat.solvers import Cadical153
from pysat.formula import CNF
from pysat.card import CardEnc, EncType

trials = int(sys.argv[1]); seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
rnd = random.Random(seed)
SKIP = int(sys.argv[3]) if len(sys.argv) > 3 else 0   # MUTATION TEST ONLY: omit step SKIP (4 or 5) of Lemma 49A
n, k, D, bs = 49, 7, 8, 5
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
def var(i, j):
    if i > j: i, j = j, i
    return i * n - i * (i + 1) // 2 + (j - i - 1) + 1
tmp = tempfile.mkdtemp()
def gen(extra, path):
    subprocess.check_call([sys.executable, os.path.join(HERE, 'gen.py'), '49', '7', '--mode', 'rigid', '--slots', '--weaken']
                          + extra + ['-o', path], stderr=subprocess.DEVNULL)
gen([], tmp + '/base.cnf'); gen(['--symbreak', '--s3'], tmp + '/s3.cnf')
base = CNF(from_file=tmp + '/base.cnf'); s3 = CNF(from_file=tmp + '/s3.cnf')
cubes = [frozenset(int(t) for t in l.split()[:-1]) for l in open(os.path.join(ROOT, 'results/cubes49_s3.txt')) if l.strip() and l[0] != 'c']
B0 = [list(range(D + 1 + b * bs, D + 1 + (b + 1) * bs)) for b in range(8)]
bof = {w: b for b in range(8) for w in B0[b]}
H = list(range(D + 1, n))

def canonicalise(E, w):
    adj = lambda a, b: frozenset((a, b)) in E
    bw = bof[w]
    # step 1: element of P taking the block of w to position 0 (its partner to position 1)
    order = [bw, bw ^ 1] + [b for b in range(8) if b // 2 != bw // 2]
    blocks = [list(B0[b]) for b in order]
    # step 2: inside B_0: w first, its mate second, the other internal edge (if any) third/fourth
    A = blocks[0]
    mate = [y for y in A if y != w and adj(w, y)]
    assert len(mate) == 1, 'w has no unique neighbour in its own block'
    rest = [y for y in A if y not in (w, mate[0])]
    other = [(p, q) for p, q in itertools.combinations(rest, 2) if adj(p, q)]
    assert len(other) <= 1
    newA = [w, mate[0]] + (list(other[0]) if other else [])
    newA += [y for y in rest if y not in newA]
    blocks[0] = A = newA
    # step 3: inside B_j (j>=2): edges B_0-B_j on the diagonal
    def diag(ref, B):
        new = [None] * bs; used = set()
        for s, a in enumerate(ref):
            nb = [b for b in B if adj(a, b)]
            assert len(nb) <= 1
            if nb: assert nb[0] not in used; new[s] = nb[0]; used.add(nb[0])
        free = [b for b in B if b not in used]
        for s in range(bs):
            if new[s] is None: new[s] = free.pop(0)
        return new
    for j in range(2, 8): blocks[j] = diag(A, blocks[j])
    # step 4: P-moves fixing B_0,B_1: swap inside pairs, then sort the three pairs (descending lex)
    dv = lambda B: tuple(1 if adj(A[s], B[s]) else 0 for s in range(bs))
    prs = []
    for j in (2, 4, 6):
        P, Q = blocks[j], blocks[j + 1]
        if dv(P) < dv(Q): P, Q = Q, P
        prs.append((P, Q))
    if SKIP != 4: prs.sort(key=lambda pq: dv(pq[0]) + dv(pq[1]), reverse=True)
    for t, (P, Q) in enumerate(prs): blocks[2 + 2 * t], blocks[3 + 2 * t] = P, Q
    # step 5: inside B_1: edges B_1-B_2 on the diagonal
    if SKIP != 5: blocks[1] = diag(blocks[2], blocks[1])
    # vertex map old -> new; u's follow their blocks; check it is in the allowed class
    perm = {0: 0}
    for newb, B in enumerate(blocks):
        oldb = bof[B[0]]; assert all(bof[y] == oldb for y in B)
        perm[oldb + 1] = newb + 1
        for s, y in enumerate(B): perm[y] = B0[newb][s]
    assert sorted(perm.values()) == list(range(n))
    # block map must preserve the partner relation (element of P composed with in-block maps)
    bm = {bof[B[0]]: nb for nb, B in enumerate(blocks)}
    assert all(bm[b ^ 1] == bm[b] ^ 1 for b in range(8))
    return {frozenset((perm[a], perm[b])) for a, b in (tuple(e) for e in E)}

ok = pre = incube = 0; tried = 0
for t in range(trials):
    w = rnd.choice(H); bw = bof[w]
    slots = [c for c in range(8) if c != (bw ^ 1)]
    s = Cadical153(bootstrap_with=base.clauses)
    for c in slots: s.add_clause([var(w, y) for y in B0[c] if y != w])          # deg w = 8
    if t % 2 == 0:
        # in even trials the other 4 vertices of w's block get degree <= 7 (one empty slot each), so
        # the diagonal vectors d_j are informative (otherwise they tend to be all-ones).  (Not all
        # other vertices: by parity, deg 0 = deg w = 8 and all others 7 is impossible.)
        top = max(base.nv, s3.nv) + 1
        for y in B0[bw]:
            if y == w: continue
            enc = CardEnc.atmost(lits=[var(y, z) for z in range(n) if z != y], bound=7, top_id=top, encoding=EncType.seqcounter)
            for cl in enc.clauses: s.add_clause(cl)
            top = max(top, enc.nv) + 1
    assum = []
    for _ in range(rnd.randint(0, 6)):
        a, b = rnd.sample(H, 2); assum.append(var(a, b) * rnd.choice([1, -1]))
    tried += 1
    if not s.solve(assumptions=assum): s.delete(); print('trial', t, 'base UNSAT under assumptions; skipped'); continue
    model = set(l for l in s.get_model() if l > 0); s.delete()
    E = {frozenset((i, j)) for i in range(n) for j in range(i + 1, n) if var(i, j) in model}
    # scramble by a random element of P and random relabellings inside every block (the base is
    # invariant under these), so that the solver's model structure does not make the test easy
    pp = list(range(4)); rnd.shuffle(pp); fl = [rnd.randint(0, 1) for _ in range(4)]
    sc = {0: 0}
    for b in range(8):
        nb = 2 * pp[b // 2] + ((b % 2) ^ fl[b // 2]); sc[b + 1] = nb + 1
        ins = list(range(bs)); rnd.shuffle(ins)
        for t_ in range(bs): sc[B0[b][t_]] = B0[nb][ins[t_]]
    E = {frozenset((sc[a], sc[b])) for a, b in (tuple(e) for e in E)}; w = sc[w]; bw = bof[w]
    sb_ = Cadical153(bootstrap_with=base.clauses)
    assert sb_.solve(assumptions=[var(i, j) if frozenset((i, j)) in E else -var(i, j) for i in range(n) for j in range(i + 1, n)]), 'scramble left the base'
    sb_.delete()
    units0 = [var(i, j) if frozenset((i, j)) in E else -var(i, j) for i in range(n) for j in range(i + 1, n)]
    s2 = Cadical153(bootstrap_with=s3.clauses); pre += s2.solve(assumptions=units0); s2.delete()
    C = canonicalise(E, w)
    units = [var(i, j) if frozenset((i, j)) in C else -var(i, j) for i in range(n) for j in range(i + 1, n)]
    s2 = Cadical153(bootstrap_with=s3.clauses); r = s2.solve(assumptions=units); s2.delete()
    us = set(units); ic = any(c <= us for c in cubes); incube += ic
    print('trial %d: w=%d (block %d) -> s3 formula %s, in a cube %s' % (t, w, bw, 'SAT' if r else 'UNSAT', ic), flush=True)
    if not r: print('FAIL: canonicalised graph violates the --s3 formula'); sys.exit(1)
    ok += 1
print('canon_s3: %d/%d canonicalised solutions satisfy gen.py --symbreak --s3 --slots --weaken; %d/%d lie in one of the 26 cubes; '
      '%d/%d already satisfied it before relabelling' % (ok, ok, incube, ok, pre, ok))
