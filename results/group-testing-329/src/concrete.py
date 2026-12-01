#!/usr/bin/env python3
"""Turn split-tree certificates into one explicit adaptive strategy on items 0..N-1.

Usage: concrete.py N K <bipartite-tree-files...>  -> writes JSON strategy + Lean file

The strategy for K_N with K tests: first test a = A(K-1) items (complete-graph recursion
A = 2,2,3,5,8,13,22,38,65,112,192), children K_a, K_{a,N-a}, K_{N-a}; complete graphs recurse
the same way; bipartite states follow a certificate tree node that dominates them
componentwise (restriction = Lemma 2.1), and star-forest terminals are expanded with
Aigner's canonical strategy.  Every candidate pair is then simulated, so the output is
checked independently of how it was built.
"""
import sys, re, json
from math import comb
sys.setrecursionlimit(100000)
A = [2, 2, 3, 5, 8, 13, 22, 38, 65, 112, 192]

def Nk(k):
    if k == 0:
        return [1]
    v = [2 ** k]
    for j in range(1, k + 1):
        v += [sum(comb(k, i) for i in range(j, k + 1))] * (2 ** (j - 1))
    return sorted(v, reverse=True)

# ---------- canonical star strategy -------------------------------------------------
ROWMAP = {}
def rowinfo(k):
    """for level k>=1: list over sorted rows i of (p, L_p, B_p, R_p)."""
    if k in ROWMAP:
        return ROWMAP[k]
    h = Nk(k - 1); s = len(h)
    vals = []
    for p in range(2 * s):
        L = h[p // 2] if p % 2 == 0 else 0
        B = h[p] if p < s else 0
        R = h[(p - 1) // 2] if p % 2 == 1 else 0
        vals.append((L + B + R, p, L, B, R))
    order = sorted(range(2 * s), key=lambda p: -vals[p][0])
    res = [vals[p][1:] for p in order]
    assert [vals[p][0] for p in order] == Nk(k)
    ROWMAP[k] = res
    return res

class Leaf:
    __slots__ = ('pair',)
    def __init__(self, pair): self.pair = pair
class Node:
    __slots__ = ('test', 'c0', 'c1', 'c2')
    def __init__(self, test, c0, c1, c2): self.test, self.c0, self.c1, self.c2 = test, c0, c1, c2

def pairs_of_bip(comps):
    return [(x, y) for X, Y in comps for x in X for y in Y]

def leaf_for(pairs):
    assert len(pairs) <= 1, pairs
    if pairs:
        x, y = pairs[0]; return Leaf((min(x, y), max(x, y)))
    return Leaf(None)

def canon_stars(stars, k):
    """stars: list of (center, leaves(list), row i in sorted N(k)), distinct rows, len(leaves)<=N(k)[i]."""
    stars = [s for s in stars if s[1]]
    pairs = [(c, l) for c, ls, _ in stars for l in ls]
    if len(pairs) <= 1:
        return leaf_for(pairs)
    assert k >= 1
    info = rowinfo(k)
    T = set(); s2, s1, s0 = [], [], []
    for c, ls, i in stars:
        p, L, B, R = info[i]
        assert len(ls) <= L + B + R
        if p % 2 == 0:
            T.add(c); t = ls[:min(len(ls), L)]; u = ls[len(t):]
            T.update(t)
            s2.append((c, t, p // 2)); s1.append((c, u, p))
            assert len(u) <= B
        else:
            t = ls[:min(len(ls), B)]; u = ls[len(t):]
            T.update(t)
            s1.append((c, t, p)); s0.append((c, u, (p - 1) // 2))
            assert len(u) <= R
    return Node(frozenset(T), canon_stars(s0, k - 1), canon_stars(s1, k - 1), canon_stars(s2, k - 1))

# ---------- certificate trees -------------------------------------------------------
class TNode:
    __slots__ = ('comps', 'k', 'cut', 'kids', 'term')
rx = re.compile(r'^( *)(\S+) @(\d+) (.*)$')
def parse_state(s):
    out = []
    if s == '0:0':
        return out
    for tok in s.split(','):
        if 'x' in tok:
            out += [(1, 1)] * int(tok.split('x')[1]); continue
        a, b = map(int, tok.split(':')); out.append((a, b))
    return out

INDEX = {}   # (normalized state, k) -> TNode (internal or terminal)
def norm(comps):
    return tuple(sorted(((max(a, b), min(a, b)) for a, b in comps if a and b), reverse=True))

def load_tree(path):
    lines = [l.rstrip('\n') for l in open(path) if l.strip() and not l.lstrip().startswith('#')]
    pos = [0]
    roots = []
    def rec():
        m = rx.match(lines[pos[0]]); pos[0] += 1
        t = TNode(); t.comps = parse_state(m.group(2)); t.k = int(m.group(3)); rest = m.group(4)
        t.cut = None; t.kids = None; t.term = None
        if rest.startswith('--['):
            t.cut = [tuple(map(int, tok.split(':'))) for tok in rest[3:rest.index(']')].split(',')]
            t.kids = [rec(), rec(), rec()]   # outcome 2, 1, 0
        else:
            t.term = rest
        key = (norm(t.comps), t.k)
        if '[see above]' not in rest and (key not in INDEX or (INDEX[key].cut is None and t.cut is not None)):
            INDEX[key] = t
        return t
    while pos[0] < len(lines):
        roots.append(rec())
    return roots

def resolve(t):
    if t.term is not None and '[see above]' in t.term:
        return INDEX[(norm(t.comps), t.k)]
    return t

def match_pieces(pieces, listed):
    """pieces: list of (n,m) (may contain zeros) in construction order; listed: child node comps.
    returns for each piece: (index in listed, swapped) or None for empty pieces."""
    used = [False] * len(listed); res = []
    for n, m in pieces:
        if n == 0 or m == 0:
            res.append(None); continue
        hit = None
        for j, (a, b) in enumerate(listed):
            if used[j]:
                continue
            if (a, b) == (n, m):
                hit = (j, False); break
            if (a, b) == (m, n) and hit is None:
                hit = (j, True)
        assert hit is not None, (pieces, listed)
        used[hit[0]] = True; res.append(hit)
    return res

def units_strategy(edges, k):
    """u <= 3^k disjoint edges: give edge i the base-3 word i; at each level put 0/1/2 of its
    endpoints into the test according to the current digit (Lemma 2.2 with R empty)."""
    assert len(edges) <= 3 ** k
    def rec(es, lev):
        if len(es) <= 1:
            return leaf_for([e for e, _ in es])
        T = set(); parts = ([], [], [])
        for (x, y), w in es:
            d = w % 3
            if d >= 1: T.add(x)
            if d == 2: T.add(y)
            parts[d].append(((x, y), w // 3))
        return Node(frozenset(T), rec(parts[0], lev - 1), rec(parts[1], lev - 1), rec(parts[2], lev - 1))
    return rec([(e, i) for i, e in enumerate(edges)], k)

def build_bip(conc, t, mp, k):
    """conc: list of (X, Y) concrete comps; t: certificate node; mp[i] = (j, swapped) maps conc
    comp i into t.comps[j] (sizes dominated); k: remaining budget (t.k <= k)."""
    t = resolve(t)
    pairs = pairs_of_bip(conc)
    if len(pairs) <= 1:
        return leaf_for(pairs)
    assert t.k <= k
    if t.cut is None:
        assert '[embedded' in t.term or '[units]' in t.term, t.term
        if all(min(a, b) == 1 and max(a, b) == 1 for a, b in t.comps) and len(t.comps) > 2 ** t.k:
            return units_strategy([(X[0], Y[0]) for X, Y in conc if X and Y], t.k)
        # star forest: assign node comps (sorted by width desc) to sorted rows of N(t.k)
        widths = []
        for j, (a, b) in enumerate(t.comps):
            assert min(a, b) == 1
            widths.append((max(a, b), j))
        widths.sort(key=lambda x: -x[0])
        rowof = {j: i for i, (w, j) in enumerate(widths)}
        N = Nk(t.k)
        stars = []
        for i, (X, Y) in enumerate(conc):
            j, sw = mp[i]
            a, b = t.comps[j]
            Xo, Yo = (Y, X) if sw else (X, Y)       # oriented as (a-side, b-side)
            if not Xo or not Yo:
                continue
            if b == 1:
                center_side, leaf_side = Yo, Xo
            else:
                center_side, leaf_side = Xo, Yo
            assert len(center_side) == 1 and len(leaf_side) <= N[rowof[j]]
            stars.append((center_side[0], list(leaf_side), rowof[j]))
        return canon_stars(stars, t.k)
    T = set()
    P2, P1, P0 = [], [], []          # concrete pieces with their node-piece index
    nodep2, nodep1, nodep0 = [], [], []
    for j, ((n, m), (a, b)) in enumerate(zip(t.comps, t.cut)):
        nodep2.append((a, b)); nodep0.append((n - a, m - b))
        nodep1.append((a, m - b)); nodep1.append((n - a, b))
    for i, (X, Y) in enumerate(conc):
        j, sw = mp[i]
        Xo, Yo = (Y, X) if sw else (X, Y)
        try:
            n, m = t.comps[j]; a, b = t.cut[j]
        except IndexError:
            print("BAD", t.comps, t.cut, t.k, mp, i, len(conc)); raise
        assert len(Xo) <= n and len(Yo) <= m
        Ao, Bo = Xo[:min(a, len(Xo))], Yo[:min(b, len(Yo))]
        T.update(Ao); T.update(Bo)
        Xr, Yr = Xo[len(Ao):], Yo[len(Bo):]
        P2.append(((Ao, Bo), j)); P0.append(((Xr, Yr), j))
        P1.append(((Ao, Yr), 2 * j)); P1.append(((Xr, Bo), 2 * j + 1))
    out = []
    for ci, (P, nodep, kid) in enumerate(((P0, nodep0, t.kids[2]), (P1, nodep1, t.kids[1]), (P2, nodep2, t.kids[0]))):
        kid_r = resolve(kid)
        mt = match_pieces(nodep, kid_r.comps)
        conc2, mp2 = [], []
        for (XY, pj) in P:
            if not XY[0] or not XY[1]:
                continue
            assert mt[pj] is not None
            conc2.append(XY); mp2.append(mt[pj])
        out.append(build_bip(conc2, kid_r, mp2, k - 1))
    return Node(frozenset(T), out[0], out[1], out[2])

def find_source(a, b, k):
    """a certificate node with a single component dominating K_{a,b}, budget <= k."""
    best = None
    for (st, kk), t in INDEX.items():
        if len(st) != 1 or kk > k:
            continue
        n, m = st[0]
        if (n >= a and m >= b) or (n >= b and m >= a):
            if best is None or n * m < best[0]:
                best = (n * m, t)
    assert best is not None, ('no source for', a, b, k)
    return best[1]

def build_sa(X, k):
    n = len(X)
    if n <= 2:
        return leaf_for([(X[0], X[1])] if n == 2 else [])
    a = min(n, A[k - 1]); b = n - a
    if b == 0:
        return build_sa(X, k - 1)
    Xa, Xb = X[:a], X[a:]
    t = find_source(a, b, k - 1)
    (nn, mm), = [(p, q) for p, q in t.comps]
    sw = not (nn >= a and mm >= b)
    mid = build_bip([(Xa, Xb)], t, [(0, sw)], k - 1)
    return Node(frozenset(Xa), build_sa(Xb, k - 1), mid, build_sa(Xa, k - 1))

def run(tree, x, y):
    d = 0
    while isinstance(tree, Node):
        r = (x in tree.test) + (y in tree.test)
        tree = (tree.c0, tree.c1, tree.c2)[r]; d += 1
    return tree.pair, d

def depth(tree):
    if isinstance(tree, Leaf):
        return 0
    return 1 + max(depth(tree.c0), depth(tree.c1), depth(tree.c2))

def count(tree):
    if isinstance(tree, Leaf):
        return 0
    return 1 + count(tree.c0) + count(tree.c1) + count(tree.c2)

def emit_lean(tree, N, K, path, ns):
    defs = []
    cnt = [0]
    def mask(S):
        v = 0
        for x in S:
            v |= 1 << x
        return v
    def rec(t):
        """returns (lean term, internal-node count of the inlined part)"""
        if isinstance(t, Leaf):
            a, b = t.pair if t.pair else (0, 0)
            return f"(.leaf {a} {b})", 0
        (c0, s0), (c1, s1), (c2, s2) = rec(t.c0), rec(t.c1), rec(t.c2)
        term = f"(.node {mask(t.test)} {c0} {c1} {c2})"
        sz = 1 + s0 + s1 + s2
        if sz <= INLINE:
            return term, sz
        cnt[0] += 1; i = cnt[0]
        defs.append(f"def n{i} : Strat := {term[1:-1]}")
        return f"n{i}", 0
    root = rec(tree)[0]
    with open(path, 'w') as f:
        f.write(f"import Formal.GroupTesting.Defs\n\nset_option linter.style.longLine false\n\n/-! Explicit {K}-test strategy for {N} items (generated by\n`open-problems/group-testing-329/src/concrete.py`). -/\n\nnamespace GroupTesting.{ns}\nopen GroupTesting\n\n")
        for d in defs:
            f.write(d + "\n")
        f.write(f"\ndef root : Strat := {root}\n\nend GroupTesting.{ns}\n")
    return cnt[0]

ROOTK = None
INLINE = 6
if __name__ == '__main__':
    N = int(sys.argv[1]); K = int(sys.argv[2]); out = sys.argv[3]
    ROOTK = K
    for p in sys.argv[4:]:
        load_tree(p)
    tree = build_sa(list(range(N)), K)
    dmax = depth(tree)
    bad = 0
    for x in range(N):
        for y in range(x + 1, N):
            g, d = run(tree, x, y)
            if g != (x, y):
                bad += 1
    print(f"N={N} K={K}: internal nodes={count(tree)} depth={dmax} wrong pairs={bad}")
    assert bad == 0 and dmax <= K
    if out != '-':
        ns = f"S{N}"
        nd = emit_lean(tree, N, K, out, ns)
        print("lean defs", nd, "->", out)
