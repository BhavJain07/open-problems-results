#!/usr/bin/env python3
"""SAT encoder for finite magmas satisfying Eq677 (x = y*(x*((y*x)*y))), optionally refuting Eq255
at a chosen point x0 (i.e. no y with y*x0 = x0), optionally invariant under a given permutation
sigma (an automorphism), optionally with row L_0 fixed to a given permutation.

Encoding (direct): M(x,y,z) <=> x*y = z.  Auxiliary P(y,x,b) <= (y*x)*y = b,  Q(y,x,c) <= x*P = c.
  M(y,x,a) & M(a,y,b) -> P(y,x,b);  P(y,x,b) & M(x,b,c) -> Q(y,x,c);  Q(y,x,c) -> M(y,c,x)
  plus the valid strengthening M(y,c,x) -> Q(y,x,c)  (L_y is a bijection with inverse Q(y,.)).
Rows are permutations (Lemma 13.1(i)); this is implied by 677 in finite magmas and is added explicitly.
With sigma: variables only for orbit representatives of pairs; M(s x, s y) = s M(x,y).
"""
import sys, itertools, json, argparse


class Enc:
    def __init__(self, n, sigma=None, dom=None):
        self.n = n
        self.dom = dom  # optional predicate dom(x,y,z) restricting the M relation
        self.sigma = sigma if sigma is not None else list(range(n))
        # powers of sigma
        pw = [list(range(n))]
        while True:
            nxt = [self.sigma[v] for v in pw[-1]]
            if nxt == pw[0]:
                break
            pw.append(nxt)
        self.pw = pw
        self.m = len(pw)
        inv = []
        for p in pw:
            q = [0] * n
            for i, v in enumerate(p):
                q[v] = i
            inv.append(q)
        self.inv = inv
        # pair orbits
        self.pinfo = [[None] * n for _ in range(n)]
        self.reps = []  # (x,y,stab_power_l)
        for x in range(n):
            for y in range(n):
                if self.pinfo[x][y] is not None:
                    continue
                r = len(self.reps)
                l = self.m
                for t in range(self.m):
                    a, b = pw[t][x], pw[t][y]
                    if t > 0 and a == x and b == y:
                        l = t
                        break
                    if self.pinfo[a][b] is None:
                        self.pinfo[a][b] = (r, t)
                self.reps.append((x, y, l))
        self.nv = 0
        self.clauses = []
        R = len(self.reps)
        # allowed values for each rep: fixed by stabiliser sigma^l
        self.allowed = []
        for (x, y, l) in self.reps:
            if l == self.m:
                self.allowed.append(set(range(n)))
            else:
                self.allowed.append({z for z in range(n) if pw[l][z] == z})
        self.Mallowed = []
        for r, (x, y, l) in enumerate(self.reps):
            a = self.allowed[r]
            if dom is not None:
                a = {z for z in a if dom(x, y, z)}
            self.Mallowed.append(a)
        self.Mv = self._block()
        self.Pv = self._block()
        self.Qv = self._block()

    def _block(self):
        base = self.nv
        self.nv += len(self.reps) * self.n
        return base

    def lit(self, base, x, y, z):
        """literal for relation(x,y)=z in block base; returns int, or True/False constant"""
        r, t = self.pinfo[x][y]
        zz = self.inv[t][z]
        if zz not in (self.Mallowed[r] if base == self.Mv else self.allowed[r]):
            return False
        return base + r * self.n + zz + 1

    def add(self, lits):
        out = []
        for l in lits:
            if l is True:
                return
            if l is False:
                continue
            if isinstance(l, tuple):  # negation marker ('-', lit)
                v = l[1]
                if v is False:
                    return
                if v is True:
                    continue
                out.append(-v)
            else:
                out.append(l)
        self.clauses.append(out)


def neg(l):
    return ('-', l)


def build(n, sigma=None, fail=None, row0=None, extra_rowperm=True, dom=None):
    E = Enc(n, sigma, dom)
    M, P, Q = E.Mv, E.Pv, E.Qv
    lit = E.lit
    add = E.add
    # exactly one value per rep pair
    for r, (x, y, l) in enumerate(E.reps):
        vals = [lit(M, x, y, z) for z in range(n)]
        vals = [v for v in vals if v is not False]
        add(vals)
        for i in range(len(vals)):
            for j in range(i + 1, len(vals)):
                add([-vals[i], -vals[j]])
    # point orbit reps
    seen = set()
    prow = []
    for y in range(n):
        if y in seen:
            continue
        for t in range(E.m):
            seen.add(E.pw[t][y])
        prow.append(y)
    # rows are permutations (only rep rows needed)
    for y in prow:
        for z in range(n):
            col = [lit(M, y, x, z) for x in range(n)]
            col = [v for v in col if v is not False]
            add(col)
            for i in range(len(col)):
                for j in range(i + 1, len(col)):
                    add([-col[i], -col[j]])
    # 677
    for r, (y, x, l) in enumerate(E.reps):
        for a in range(n):
            ma = lit(M, y, x, a)
            if ma is False:
                continue
            for b in range(n):
                add([neg(ma), neg(lit(M, a, y, b)), lit(P, y, x, b)])
        for b in range(n):
            pb = lit(P, y, x, b)
            if pb is False:
                continue
            for c in range(n):
                add([neg(pb), neg(lit(M, x, b, c)), lit(Q, y, x, c)])
        # exactness of P, Q (valid on the intended assignment): bidirectional propagation
        for a in range(n):
            ma = lit(M, y, x, a)
            if ma is False:
                continue
            for b in range(n):
                add([neg(ma), neg(lit(P, y, x, b)), lit(M, a, y, b)])
        for b in range(n):
            pb = lit(P, y, x, b)
            if pb is False:
                continue
            for c in range(n):
                add([neg(pb), neg(lit(Q, y, x, c)), lit(M, x, b, c)])
        for c in range(n):
            add([neg(lit(Q, y, x, c)), lit(M, y, c, x)])
            add([neg(lit(M, y, c, x)), lit(Q, y, x, c)])
    if fail is not None:
        for y in range(n):
            add([neg(lit(M, y, fail, fail))])
    if row0 is not None:
        for x in range(n):
            add([lit(M, 0, x, row0[x])])
    return E


def write_cnf(E, path):
    with open(path, 'w') as f:
        f.write('p cnf %d %d\n' % (E.nv, len(E.clauses)))
        for c in E.clauses:
            f.write(' '.join(map(str, c)) + ' 0\n')


def decode(E, model_set):
    n = E.n
    T = [[None] * n for _ in range(n)]
    for x in range(n):
        for y in range(n):
            for z in range(n):
                l = E.lit(E.Mv, x, y, z)
                if l is not False and l in model_set:
                    T[x][y] = z
    return T


def cycle_perm(n, parts):
    """permutation of {0..n-1} with consecutive cycles of the given lengths"""
    p = list(range(n))
    s = 0
    for L in parts:
        for i in range(L):
            p[s + i] = s + (i + 1) % L
        s += L
    assert s == n
    return p


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('n', type=int)
    ap.add_argument('--sigma', type=str, default=None, help='cycle type of automorphism, e.g. 7,7,1')
    ap.add_argument('--fail', type=int, default=None)
    ap.add_argument('--row0', type=str, default=None, help='cycle type of L_0 (0 in first cycle)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    sigma = cycle_perm(a.n, [int(v) for v in a.sigma.split(',')]) if a.sigma else None
    row0 = cycle_perm(a.n, [int(v) for v in a.row0.split(',')]) if a.row0 else None
    E = build(a.n, sigma, a.fail, row0)
    write_cnf(E, a.out)
    print('vars', E.nv, 'clauses', len(E.clauses), file=sys.stderr)
