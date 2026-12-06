#!/usr/bin/env python3
"""AUDIT step 10: semantic comparison of gen49.py and the independent encoder indep49.py on the
weakened (satisfiable) instances, plus a direct Python evaluation of the definitions.

For an m-vector:
  * random models of  gen49 --weaken  (no sym)  and of  indep49 --weaken --nosym  are cross-checked:
    each must satisfy the other encoder's no-sym formula, and the Python predicate 'in S_m^weak';
  * for each such graph G, and for the graph G' obtained by lex-descent with L_m (as in the proof of
    Prop. 49sound), the verdicts of  gen49 --weaken --sym,  indep49 --weaken  and the Python
    predicate  'v(G) <=lex v(G^g) for all g in L_m'  must agree;
  * random planted partial structures (random literals over H-H pairs) must get the same SAT/UNSAT
    verdict from both --sym formulas.
usage: indep49_compare.py m trials [seed]
"""
import sys, subprocess, random, itertools, tempfile, os
from pysat.formula import CNF
from pysat.solvers import Cadical153
m = sys.argv[1]; trials = int(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
rnd = random.Random(seed)
HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
T = tempfile.mkdtemp()
def g49(args, f): subprocess.run([PY, HERE + '/gen49.py', '--mvec', m, '--weaken'] + args + ['-o', f], check=True, stderr=subprocess.DEVNULL)
def ind(args, f): subprocess.run([PY, HERE + '/indep49.py', m, '--weaken'] + args + ['-o', f], check=True, stderr=subprocess.DEVNULL)
g49([], T + '/gw.cnf'); g49(['--sym'], T + '/gws.cnf'); ind(['--nosym'], T + '/iw.cnf'); ind([], T + '/iws.cnf')
S = {k: Cadical153(bootstrap_with=CNF(from_file=T + '/%s.cnf' % k).clauses) for k in ('gw', 'gws', 'iw', 'iws')}
for k in S: os.remove(T + '/%s.cnf' % k)
n = 49; M = [int(c) for c in m]
idx = {}; c = 0
for i in range(n):
    for j in range(i + 1, n): c += 1; idx[(i, j)] = c
X = lambda i, j: idx[(min(i, j), max(i, j))]
U = list(range(1, 9)); BLK = [[9 + 5 * b + t for t in range(5)] for b in range(8)]; H = list(range(9, n))
bof = {v: b for b in range(8) for v in BLK[b]}

# ---- python predicate for S_m^weak (C4 only on quadruples meeting {0..8}) -- direct from definitions
def in_Sm_weak(E):
    adj = {v: set() for v in range(n)}
    for i, j in E: adj[i].add(j); adj[j].add(i)
    if adj[0] != set(U): return 'N(0)'
    for b in range(8):
        if adj[U[b]] != {0, U[b ^ 1]} | set(BLK[b]): return 'row u'
    for v in range(1, n):
        if len(adj[v]) != 7: return 'deg %d' % v
    for b in range(8):
        B = BLK[b]
        want = ({frozenset((B[0], B[1]))} if M[b] >= 1 else set()) | ({frozenset((B[2], B[3]))} if M[b] == 2 else set())
        have = {frozenset((p, q)) for p, q in itertools.combinations(B, 2) if q in adj[p]}
        if have != want: return 'block %d' % b
    for a, b in itertools.combinations(range(n), 2):   # C4: two vertices with 2 common nbrs, except all-H quads
        com = adj[a] & adj[b]
        for y, z in itertools.combinations(sorted(com), 2):
            if min(a, b, y, z) < 9: return 'C4'
    # slot condition is a CONSEQUENCE (Lemma 49cons); check it too
    for w in H:
        b = bof[w]; empty = sum(1 for c in range(8) if c != (b ^ 1) and not (adj[w] & (set(BLK[c]) - {w})))
        if empty > 1: return 'slot'
    return True

def LM():
    L = []
    for sig in itertools.permutations(range(4)):
        for fl in itertools.product((0, 1), repeat=4):
            bm = {2 * r + e: 2 * sig[r] + (e ^ fl[r]) for r in range(4) for e in (0, 1)}
            if all(bm[b] == b for b in range(8)) or any(M[bm[b]] != M[b] for b in range(8)): continue
            g = list(range(n))
            for b in range(8):
                g[U[b]] = U[bm[b]]
                for t in range(5): g[BLK[b][t]] = BLK[bm[b]][t]
            L.append(g)
    for b in range(8):
        B = BLK[b]
        mt = {frozenset((0, 1))} | ({frozenset((2, 3))} if M[b] == 2 else set())
        for pi in itertools.permutations(range(5)):
            if pi == tuple(range(5)): continue
            ok = (M[b] == 0 and sum(1 for s in range(5) if pi[s] != s) == 2) or \
                 (M[b] > 0 and {frozenset((pi[s], pi[t])) for s, t in map(tuple, mt)} == mt)
            if ok:
                g = list(range(n))
                for s in range(5): g[B[s]] = B[pi[s]]
                L.append(g)
    return L
L = LM()
ORDER = [(p, q) for b in range(8) for c in range(b + 1, 8) if c != b ^ 1 for p in BLK[b] for q in BLK[c]][:400]
def vec(E, g=None):
    if g is None: return [1 if (p, q) in E else 0 for p, q in ORDER]
    return [1 if (min(g[p], g[q]), max(g[p], g[q])) in E else 0 for p, q in ORDER]   # v(E^g)
def lexok(E): v = vec(E); return all(v <= vec(E, g) for g in L)
def descend(E):
    while True:
        v = vec(E)
        for g in L:
            if vec(E, g) < v:
                E = {(min(a, b), max(a, b)) for a in range(n) for b in range(a + 1, n) if (min(g[a], g[b]), max(g[a], g[b])) in E}
                break
        else: return E
def units(E): return [X(i, j) if (i, j) in E else -X(i, j) for i in range(n) for j in range(i + 1, n)]
def model_graph(s): md = set(l for l in s.get_model() if 0 < l <= 1176); return {k for k, v in idx.items() if v in md}

stats = dict(graphs=0, lexpos=0, lexneg=0, partial_sat=0, partial_unsat=0)
bad = []
for t in range(trials):
    src = 'gw' if t % 2 == 0 else 'iw'
    assum = [X(*rnd.sample(H, 2)) * rnd.choice((1, -1)) for _ in range(rnd.randint(0, 8))]
    if not S[src].solve(assumptions=assum): continue
    E = model_graph(S[src])
    Gd = descend(E)
    for G in (E, Gd):
        u = units(G); stats['graphs'] += 1
        p = in_Sm_weak(G)
        a, b = S['gw'].solve(assumptions=u), S['iw'].solve(assumptions=u)
        if not (p is True and a and b): bad.append(('nosym', t, p, a, b))
        lp = lexok(G)
        a, b = S['gws'].solve(assumptions=u), S['iws'].solve(assumptions=u)
        if not (a == b == lp): bad.append(('sym', t, lp, a, b))
        stats['lexpos' if lp else 'lexneg'] += 1
    # planted partial structure: random literals over H-H pairs (mostly agreeing with the descended
    # graph Gd, which satisfies both --sym formulas, sometimes random)
    pairs = [(i, j) for i in H for j in H if i < j]
    part = []
    for (i, j) in rnd.sample(pairs, rnd.randint(5, 200)):
        val = ((i, j) in Gd) if rnd.random() < 0.9 else (rnd.random() < 0.5)
        part.append(X(i, j) if val else -X(i, j))
    a, b = S['gws'].solve(assumptions=part), S['iws'].solve(assumptions=part)
    if a != b: bad.append(('partial', t, a, b))
    stats['partial_sat' if a else 'partial_unsat'] += 1
print('m=%s |L_m|=%d %s disagreements=%d %s' % (m, len(L), stats, len(bad), bad[:5]))
