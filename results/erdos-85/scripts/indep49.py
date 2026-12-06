#!/usr/bin/env python3
"""AUDIT: independent encoder of the s=1 formulas F_m of paper/f49_draft.tex (Case B), written from
the paper's definitions (S_m, the fixed rows, Lemma 49cons slot condition, the list L_m and the
variable order e_1..e_400), for comparison with gen49.py (AUDIT49_PLAN.md step 10).

Deliberate differences from gen49.py: own variable allocation for auxiliaries, an own
sequential-counter encoding of "exactly 7" with full equivalences (the counter bits are functionally
determined by the edges), and an own lex encoding with full equivalences for the prefix-equality
bits.  So for every total assignment of the 1176 edge variables, this formula has at most one
extension, and it has one iff the graph satisfies the definitions.

Edge variables: x(i,j) for 0<=i<j<=48 are 1..1176 in lexicographic order of (i,j) (as in gen49.py,
so cubes from the certificates can be applied to this formula).

usage: indep49.py MVEC [--nosym] [--weaken] [-o out.cnf]
  --weaken   TEST ONLY: omit C4 clauses whose 4 vertices all lie in H = {9..48}
"""
import sys, itertools, argparse

ap = argparse.ArgumentParser()
ap.add_argument('mvec'); ap.add_argument('--nosym', action='store_true'); ap.add_argument('--weaken', action='store_true')
ap.add_argument('-o', default='-')
A = ap.parse_args()
M = [int(ch) for ch in A.mvec]
assert len(M) == 8 and set(M) <= {0, 1, 2}

N = 49
V = range(N)
# --- the labelling of Section "Structure"
U = [b + 1 for b in range(8)]                           # u_b = b+1
BLK = [[9 + 5 * b + t for t in range(5)] for b in range(8)]   # B_b[t] = 9+5b+t
H = [v for v in V if v >= 9]
block_of = {v: b for b in range(8) for v in BLK[b]}

# --- variables
EDGEVAR = {}
cnt = 0
for i in V:
    for j in V:
        if i < j:
            cnt += 1; EDGEVAR[(i, j)] = cnt
assert cnt == 1176
def X(i, j):
    return EDGEVAR[(i, j)] if i < j else EDGEVAR[(j, i)]
nextvar = [cnt]
def fresh():
    nextvar[0] += 1; return nextvar[0]

F = []
# --- C4-freeness: every 4-cycle of K_49 is not contained in G
for a, b, c, d in itertools.combinations(V, 4):
    if A.weaken and a >= 9: continue          # a = min, so all four in H
    for cyc in ((a, b, c, d), (a, c, d, b), (a, d, b, c)):
        # cycles a-b-c-d, a-c-d-b, a-d-b-c : the three Hamiltonian cycles on {a,b,c,d}
        F.append([-X(cyc[k], cyc[(k + 1) % 4]) for k in range(4)])

# --- prescribed pairs (fixed rows of 0..8, and pairs inside blocks according to m)
def prescribed_value(i, j):
    """value of pair ij prescribed by the definition of S_m, or None"""
    if i > j: i, j = j, i
    if i == 0: return j in U                                  # N(0) = {1..8}
    if i in U:                                                # N(u_b) = {0, u_{b xor 1}} u B_b
        b = i - 1
        return (j == U[b ^ 1]) or (j in BLK[b])
    if block_of.get(i) is not None and block_of.get(i) == block_of.get(j):
        b = block_of[i]; s, t = BLK[b].index(i), BLK[b].index(j)
        return ((s, t) == (0, 1) and M[b] >= 1) or ((s, t) == (2, 3) and M[b] == 2)
    return None
for i, j in itertools.combinations(V, 2):
    v = prescribed_value(i, j)
    if v is not None: F.append([X(i, j) if v else -X(i, j)])

# --- degree exactly 7 for 1..48 (own sequential counter, full equivalences)
def exactly(lits, k):
    # S[r][c] <-> at least c of lits[0..r-1] are true, c = 1..k+1
    K = k + 1
    prev = [None] * (K + 1)            # prev[c] for r = 0: false (represented by None)
    for r, x in enumerate(lits):
        cur = [None] * (K + 1)
        for c in range(1, K + 1):
            s = fresh(); cur[c] = s
            p_c, p_c1 = prev[c], (prev[c - 1] if c > 1 else 'TRUE')
            # s <-> p_c or (p_c1 and x)
            # (=>) direction
            cl = [-s]
            if p_c is not None: cl.append(p_c)
            if p_c1 == 'TRUE': F.append(cl + [x])
            elif p_c1 is None: F.append(cl)            # s -> p_c  (p_c1 false)
            else:
                F.append(cl + [x]); F.append(cl + [p_c1])
            # (<=) direction
            if p_c is not None: F.append([s, -p_c])
            if p_c1 == 'TRUE': F.append([s, -x])
            elif p_c1 is not None: F.append([s, -p_c1, -x])
        prev = cur
    F.append([prev[k]]); F.append([-prev[k + 1]])
for i in range(1, N):
    exactly([X(i, j) for j in V if j != i], 7)

# --- slot clauses (Lemma 49cons): w in B_b has slots B_b and B_c (c not in {b, b^1}); at most one empty
for w in H:
    b = block_of[w]
    slots = [c for c in range(8) if c != (b ^ 1)]
    lits = {c: [X(w, y) for y in BLK[c] if y != w] for c in slots}
    for c1, c2 in itertools.combinations(slots, 2):
        F.append(lits[c1] + lits[c2])

# --- symmetry breaking
def group_P():
    """all 384 elements of P as dicts on V"""
    out = []
    for sig in itertools.permutations(range(4)):
        for flips in itertools.product((0, 1), repeat=4):
            bmap = {2 * r + e: 2 * sig[r] + (e ^ flips[r]) for r in range(4) for e in (0, 1)}
            g = {0: 0}
            for b in range(8):
                g[U[b]] = U[bmap[b]]
                for t in range(5): g[BLK[b][t]] = BLK[bmap[b]][t]
            out.append((g, bmap))
    return out
def L_m():
    L = []
    for g, bmap in group_P():
        if all(g[v] == v for v in V): continue
        if all(M[bmap[b]] == M[b] for b in range(8)): L.append(g)
    for b in range(8):
        B = BLK[b]
        if M[b] == 0:
            for s, t in itertools.combinations(range(5), 2):
                g = {v: v for v in V}; g[B[s]], g[B[t]] = B[t], B[s]; L.append(g)
        else:
            match = {frozenset((0, 1))} | ({frozenset((2, 3))} if M[b] == 2 else set())
            for pi in itertools.permutations(range(5)):
                if pi == tuple(range(5)): continue
                if {frozenset((pi[s], pi[t])) for s, t in map(tuple, match)} == match:
                    g = {v: v for v in V}
                    for s in range(5): g[B[s]] = B[pi[s]]
                    L.append(g)
    return L
ORDER = []
for b in range(8):
    for c in range(8):
        if b < c and c != (b ^ 1):
            for p in BLK[b]:
                for q in BLK[c]: ORDER.append((p, q))
ORDER = ORDER[:400]

def lex_leq(xs, ys):
    """xs <=lex ys (1 > 0). eq[k] <-> xs, ys agree on positions < k; constraint eq[k] -> (xs[k] -> ys[k])"""
    eq = fresh(); F.append([eq])
    for k, (x, y) in enumerate(zip(xs, ys)):
        F.append([-eq, -x, y])
        if k + 1 < len(xs):
            nx = fresh()
            # nx <-> eq and (x <-> y)
            F.append([-nx, eq]); F.append([-nx, -x, y]); F.append([-nx, x, -y])
            F.append([nx, -eq, x, y]); F.append([nx, -eq, -x, -y])
            eq = nx

NL = 0
if not A.nosym:
    L = L_m(); NL = len(L)
    for g in L:
        lex_leq([X(p, q) for p, q in ORDER], [X(g[p], g[q]) for p, q in ORDER])

out = sys.stdout if A.o == '-' else open(A.o, 'w')
out.write('c indep49.py mvec=%s sym=%s weaken=%s |L_m|=%d\n' % (A.mvec, not A.nosym, A.weaken, NL))
out.write('p cnf %d %d\n' % (nextvar[0], len(F)))
for cl in F: out.write(' '.join(map(str, cl)) + ' 0\n')
print('c indep49 mvec %s: %d vars, %d clauses, |L_m| = %d' % (A.mvec, nextvar[0], len(F), NL), file=sys.stderr)
