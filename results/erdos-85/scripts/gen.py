#!/usr/bin/env python3
"""CNF generator: C4-free graph on n vertices with minimum degree >= k.

Variables x(a,b), a<b, give the adjacency. Constraints:
  * C4-free: for every 4-cycle a-b-c-d-a of K_n, the clause (-ab -bc -cd -da).
  * min degree: for every vertex a, sum_b x(a,b) >= k (sequential counter / totalizer from pysat).

Modes:
  --mode free        no extra assumptions (sound for any n,k).
  --mode rigid       n = D*(k-1) - 2*floor(D/2) + D + 1 with D = k+1 odd... exactly the
                     "degree-(k+1) vertex" structure, valid for n = k^2, k odd (see WRITEUP lemma):
                     vertex 0 has neighbours 1..D (D=k+1, even), N(0) is perfectly matched
                     (1-2, 3-4, ...), each u_i has degree exactly k, and its k-2 further
                     neighbours A_i are consecutive blocks partitioning the rest.
  --mode moore       vertex 0 has degree k, N(0) independent, each u_i has exactly k-1
                     further neighbours, blocks partition the rest (n = k^2+1). This is an
                     ASSUMPTION used only for SAT witness searches (validation on HS graph).
  --symbreak         (rigid mode only) the block relabelling normalisation described in WRITEUP.
"""
import argparse, itertools, sys
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

ap = argparse.ArgumentParser()
ap.add_argument('n', type=int); ap.add_argument('k', type=int)
ap.add_argument('--mode', default='free', choices=['free', 'rigid', 'moore'])
ap.add_argument('--symbreak', action='store_true')
ap.add_argument('--lex0', action='store_true', help='free mode: vertex 0 adjacent to 1..k (any vertex has degree>=k; relabel)')
ap.add_argument('--enc', default='seqcounter')
ap.add_argument('--slots', action='store_true', help='rigid: add implied clauses: each H vertex misses <= relax+1... at most one empty slot')
ap.add_argument('--weaken', action='store_true', help='TEST ONLY: drop C4 clauses on 4 H-vertices from 4 distinct blocks (symmetry-invariant)')
ap.add_argument('--tri', action='store_true', help='rigid, n=k^2: implied triangle clauses (T1: every H vertex in a triangle; T2: a vertex with all k slots filled (degree k+1) has a perfectly matched neighbourhood)')
ap.add_argument('--s1', action='store_true', help='rigid: CASE s=1 (vertex 0 is the only vertex of degree k+1): all other vertices have degree <= k')
ap.add_argument('--s3', action='store_true', help='rigid+symbreak: CASE s>=3: a second degree-(k+1) vertex w lies in H; w is placed at A_1[0] (mate A_1[1]); S2 is dropped')
ap.add_argument('--s2min', action='store_true', help='symbreak: S2 picks A_1 with MINIMUM internal matching instead of maximum')
ap.add_argument('--allm', type=int, default=None, help='CASE: every block has exactly this many internal edges')
ap.add_argument('--cn', action='store_true', help='CORE (s=1, H 6-regular): implied counting: each H vertex shares an H-neighbour with exactly 30 vertices of other blocks')
ap.add_argument('--trimin', type=int, default=0, help='every vertex lies in at least this many triangles (used for n=46 after the t=2 case is refuted)')
ap.add_argument('--emin', type=int, default=0, help='CASE (core split by max missing-slot multiplicity): every pair of non-partner blocks spans >= emin edges')
ap.add_argument('--aut', default=None, help='WITNESS SEARCH ONLY: p:f  impose the automorphism with f fixed points 0..f-1 and (n-f)/p cycles of length p')
ap.add_argument('--relax', type=int, default=0, help='TEST ONLY (rigid): vertices > k+1 need degree >= k-relax')
ap.add_argument('--extra', default=None, help='TEST ONLY: file of extra clauses (DIMACS lines, adjacency vars only)')
ap.add_argument('-o', default='-')
a = ap.parse_args()
n, k = a.n, a.k

pool = IDPool()
def x(i, j):
    if i > j: i, j = j, i
    return pool.id(('x', i, j))
for i in range(n):
    for j in range(i + 1, n):
        x(i, j)
nx = pool.top
clauses = []

# C4-free
HB = {}
if a.weaken and a.mode == 'rigid':
    D_ = k + 1; bs_ = k - 2
    for w in range(D_ + 1, n): HB[w] = (w - D_ - 1) // bs_
for quad in itertools.combinations(range(n), 4):
    a0, b0, c0, d0 = quad
    if HB and all(q in HB for q in quad) and len({HB[q] for q in quad}) == 4: continue
    for (p, q, r, s) in ((a0, b0, c0, d0), (a0, b0, d0, c0), (a0, c0, b0, d0)):
        clauses.append([-x(p, q), -x(q, r), -x(r, s), -x(s, p)])

# min degree
enc = {'seqcounter': EncType.seqcounter, 'totalizer': EncType.totalizer,
       'sortnetwrk': EncType.sortnetwrk, 'cardnetwrk': EncType.cardnetwrk}[a.enc]
for i in range(n):
    lits = [x(i, j) for j in range(n) if j != i]
    kk = k - a.relax if (a.mode != 'free' and i > k + 1) else k
    cnf = CardEnc.atleast(lits=lits, bound=kk, vpool=pool, encoding=enc)
    clauses.extend(cnf.clauses)
    if a.s1 and i > 0:
        clauses.extend(CardEnc.atmost(lits=lits, bound=k, vpool=pool, encoding=enc).clauses)

def fix(i, j, val):
    clauses.append([x(i, j)] if val else [-x(i, j)])

blocks = []
if a.mode in ('rigid', 'moore'):
    if a.mode == 'rigid':
        D = k + 1; assert D % 2 == 0
        bs = k - 2
        partner = {u: (u + 1 if u % 2 == 1 else u - 1) for u in range(1, D + 1)}
    else:
        D = k; bs = k - 1; partner = {}
    assert n == 1 + D + D * bs, (n, D, bs)
    U = list(range(1, D + 1))
    nxt = D + 1
    for u in U:
        blocks.append(list(range(nxt, nxt + bs))); nxt += bs
    for j in range(1, n):
        fix(0, j, j in U)
    for u in U:
        for w in range(1, n):
            if w == u: continue
            inside = (w in U and partner.get(u) == w) or (w in blocks[u - 1])
            if w in U:
                fix(u, w, partner.get(u) == w)
            else:
                fix(u, w, w in blocks[u - 1])

if a.mode == 'rigid' and a.slots and a.relax == 0:
    # Implied clauses: w in A_i has deg_H >= k-1 and <= 1 neighbour in each of its k slots
    # (own block, k-1 non-partner blocks), so at most one slot is empty:
    # for every two slots S,T: (OR of edges w-S) or (OR of edges w-T).
    for bi, Bi in enumerate(blocks):
        slots = [b for b in range(len(blocks)) if b != (bi ^ 1)]
        for w in Bi:
            sl = [[x(w, y) for y in blocks[b] if y != w] for b in slots]
            for S, T in itertools.combinations(sl, 2):
                clauses.append(S + T)

if a.mode == 'rigid' and a.tri and a.relax == 0:
    H = list(range(k + 2, n))
    bof = {w: (w - k - 2) // (k - 2) for w in H}
    tv = {}
    def tri(w, y, z):
        key = tuple(sorted((w, y, z)))
        if key not in tv:
            t = pool.id(('tri',) + key); tv[key] = t
            p, q, r = key
            clauses.extend([[-t, x(p, q)], [-t, x(p, r)], [-t, x(q, r)]])
        return tv[key]
    # filled-slot indicators f(w,b) -> OR of edges (only this direction is needed: we use -f)
    fv = {}
    def filled(w, b):
        if (w, b) not in fv:
            f = pool.id(('fill', w, b)); fv[(w, b)] = f
            for y in blocks[b]:
                if y != w: clauses.append([f, -x(w, y)])   # edge -> filled
        return fv[(w, b)]
    for w in H:
        bi = bof[w]
        others = [y for y in range(n) if y != w]
        # T1: w lies in a triangle (possible triangles inside N(w))
        T1 = [tri(w, y, z) for y, z in itertools.combinations(others, 2)]
        clauses.append(T1)
        # T2: all k slots filled -> every neighbour y of w has a common neighbour with w
        slots = [b for b in range(len(blocks)) if b != (bi ^ 1)]
        neg = [-filled(w, b) for b in slots]
        for y in others:
            clauses.append([-x(w, y)] + neg + [tri(w, y, z) for z in others if z != y])

def lex_geq(X, Y):
    """X >=lex Y (forcing-only encoding with prefix-equality aux vars)."""
    e = pool.id(('lexaux', len(clauses), 0)); clauses.append([e])
    for i in range(len(X)):
        clauses.append([-e, X[i], -Y[i]])
        if i + 1 < len(X):
            e2 = pool.id(('lexaux', len(clauses), i + 1))
            clauses.append([-e, -X[i], -Y[i], e2])
            clauses.append([-e, X[i], Y[i], e2])
            e = e2

if a.mode == 'rigid' and a.symbreak:
    B = blocks  # B[0]=A_1 (partner B[1]), B[2]=A_3 ... ; pairs (B0,B1),(B2,B3),...
    A1 = B[0]
    # (S1) A_1 internal matching is a prefix of (0,1),(2,3),...
    canon = [(A1[2*r], A1[2*r+1]) for r in range(bs // 2)]
    for p, q in itertools.combinations(A1, 2):
        if (p, q) not in canon: fix(p, q, False)
    for r in range(1, len(canon)):
        clauses.append([-x(*canon[r]), x(*canon[r-1])])
    # (S2) A_1 has a maximum-size internal matching among all blocks:
    #      if canon[r] is absent then every block has <= r internal edges
    for j in (range(1, len(B)) if not a.s3 else []):
        E = [x(p, q) for p, q in itertools.combinations(B[j], 2)]
        for r in range(len(canon)):
            if not a.s2min:
                cnf = CardEnc.atmost(lits=E, bound=r, vpool=pool, encoding=EncType.seqcounter)
                for c in cnf.clauses:
                    clauses.append(c + [x(*canon[r])])
            else:
                # if canon[r] present (m_1 >= r+1) then every block has >= r+1 internal edges
                cnf = CardEnc.atleast(lits=E, bound=r + 1, vpool=pool, encoding=EncType.seqcounter)
                for c in cnf.clauses:
                    clauses.append(c + [-x(*canon[r])])
    # (S3) edges between A_1 and A_j (j>=3) lie on the diagonal
    for j in range(2, len(B)):
        for s_ in range(bs):
            for t in range(bs):
                if s_ != t: fix(A1[s_], B[j][t], False)
    # (S4) lex order of the diagonal vectors over the pairs 2..: within-pair and between pairs
    dvec = {j: [x(A1[s_], B[j][s_]) for s_ in range(bs)] for j in range(2, len(B))}
    pairs = [(j, j + 1) for j in range(2, len(B), 2)]
    for (p, q) in pairs:
        lex_geq(dvec[p], dvec[q])
    for (p, q), (p2, q2) in zip(pairs, pairs[1:]):
        lex_geq(dvec[p] + dvec[q], dvec[p2] + dvec[q2])
    if a.s3:
        # A_1[0] has degree k+1: mate A_1[1] and all diagonal neighbours present
        fix(A1[0], A1[1], True)
        for j in range(2, len(B)): fix(A1[0], B[j][0], True)
    # (S5) edges between A_2 and A_3 lie on the diagonal
    for s_ in range(bs):
        for t in range(bs):
            if s_ != t: fix(B[1][s_], B[2][t], False)

if a.mode == 'rigid' and a.allm is not None:
    for Bj in blocks:
        E = [x(p, q) for p, q in itertools.combinations(Bj, 2)]
        clauses.extend(CardEnc.equals(lits=E, bound=a.allm, vpool=pool, encoding=EncType.seqcounter).clauses)

if a.mode == 'rigid' and a.cn:
    Hs = list(range(k + 2, n)); bsz = k - 2
    bo = lambda w: (w - k - 2) // bsz
    cv = {}
    for p, q in itertools.combinations(Hs, 2):
        if bo(p) == bo(q): continue
        c = pool.id(('cn', p, q)); cv[(p, q)] = cv[(q, p)] = c
        ts = []
        for z in Hs:
            if z in (p, q): continue
            t = pool.id(('pth', p, z, q))
            clauses.extend([[-t, x(p, z)], [-t, x(z, q)], [t, -x(p, z), -x(z, q)], [c, -t]])
            ts.append(t)
        clauses.append([-c] + ts)
    target = (k - 1) * (k - 2)   # deg_H*(deg_H-1) = 6*5 = 30
    for w in Hs:
        lits = [cv[(w, y)] for y in Hs if bo(y) != bo(w)]
        clauses.extend(CardEnc.equals(lits=lits, bound=target, vpool=pool, encoding=EncType.seqcounter).clauses)

if a.trimin:
    tv3 = {}
    def tri3(p, q, r):
        key = tuple(sorted((p, q, r)))
        if key not in tv3:
            t = pool.id(('tri3',) + key); tv3[key] = t
            clauses.extend([[-t, x(key[0], key[1])], [-t, x(key[0], key[2])], [-t, x(key[1], key[2])]])
        return tv3[key]
    for w in range(n):
        lits = [tri3(w, y, z) for y, z in itertools.combinations([u for u in range(n) if u != w], 2)]
        clauses.extend(CardEnc.atleast(lits=lits, bound=a.trimin, vpool=pool, encoding=EncType.seqcounter).clauses)

if a.mode == 'rigid' and a.emin:
    for bi, Bi in enumerate(blocks):
        for bj in range(bi + 1, len(blocks)):
            if bj == (bi ^ 1): continue
            E = [x(p, q) for p in Bi for q in blocks[bj]]
            clauses.extend(CardEnc.atleast(lits=E, bound=a.emin, vpool=pool, encoding=EncType.seqcounter).clauses)

if a.aut:
    pp, ff = map(int, a.aut.split(':')); assert (n - ff) % pp == 0
    sig = list(range(n))
    for c in range((n - ff) // pp):
        base_ = ff + c * pp
        for t in range(pp): sig[base_ + t] = base_ + (t + 1) % pp
    for i in range(n):
        for j in range(i + 1, n):
            u_, w_ = x(i, j), x(sig[i], sig[j])
            if u_ != w_: clauses.extend([[-u_, w_], [u_, -w_]])

if a.mode == 'free' and a.lex0:
    for j in range(1, k + 1): fix(0, j, True)

if a.extra:
    for line in open(a.extra):
        if line.strip(): clauses.append([int(t) for t in line.split() if t != '0'])

out = sys.stdout if a.o == '-' else open(a.o, 'w')
out.write('c n=%d k=%d mode=%s symbreak=%s; adjacency vars 1..%d in order (0,1),(0,2),..\n' % (n, k, a.mode, a.symbreak, nx))
out.write('p cnf %d %d\n' % (pool.top, len(clauses)))
for c in clauses:
    out.write(' '.join(map(str, c)) + ' 0\n')
