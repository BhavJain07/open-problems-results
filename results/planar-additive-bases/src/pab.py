#!/usr/bin/env python3
"""SAT encoder for minimum additive bases of finite target sets in Z^2.

Problem: given a finite domain D (candidate element positions) and target T,
decide whether there is A subset of D with |A| <= k and A + A >= T
(self-sums allowed).

Encoding
  x_p          : p in A (p in D)
  y_{p,q}      : p,q both in A (p < q); clauses y -> x_p, y -> x_q
  coverage     : for every t in T:  OR_{p<=q, p+q=t} (x_p if p==q else y_{p,q})
  cardinality  : sequential counter over a fixed order of D, with full
                 equivalence r_{i,j} <-> [|A cap first i| >= j]; total <= k.
  optional     : extra lower-bound lemmas |A cap S| >= m for given sets S,
                 each via its own counter (only lemmas we certify separately).
  optional     : lex-leader symmetry breaking for a list of permutations g
                 of D that map solutions to solutions (x <=lex x o g).
  optional     : forced points (unit clauses), justified by the caller.
"""
import sys, itertools


class CNF:
    def __init__(self):
        self.nv = 0
        self.clauses = []

    def new(self):
        self.nv += 1
        return self.nv

    def add(self, c):
        self.clauses.append(c)

    def write(self, path, comments=()):
        with open(path, "w") as f:
            for c in comments:
                f.write("c %s\n" % c)
            f.write("p cnf %d %d\n" % (self.nv, len(self.clauses)))
            for c in self.clauses:
                f.write(" ".join(map(str, c)) + " 0\n")


def counter(cnf, lits, K):
    """Sequential counter with full equivalence.
    Returns R where R[i][j] (1<=j<=K+1) is a literal true iff at least j of
    lits[0:i] are true (for j <= i). R[i][j] for j > i is None (false)."""
    n = len(lits)
    R = [[None] * (K + 2) for _ in range(n + 1)]
    for i in range(1, n + 1):
        x = lits[i - 1]
        for j in range(1, min(i, K + 1) + 1):
            r = cnf.new()
            R[i][j] = r
            prev_j = R[i - 1][j]        # at least j among first i-1
            prev_j1 = R[i - 1][j - 1] if j > 1 else True  # at least j-1
            # r <-> prev_j or (prev_j1 and x)
            # r -> prev_j or prev_j1 ; r -> prev_j or x
            if prev_j is None:
                if prev_j1 is True:
                    cnf.add([-r, x]); cnf.add([r, -x])
                else:
                    cnf.add([-r, prev_j1]); cnf.add([-r, x]); cnf.add([r, -prev_j1, -x])
            else:
                cnf.add([-prev_j, r])
                if prev_j1 is True:
                    cnf.add([-r, prev_j, x]); cnf.add([r, -x])
                else:
                    cnf.add([-r, prev_j, prev_j1]); cnf.add([-r, prev_j, x])
                    cnf.add([r, -prev_j1, -x])
    return R


def encode(D, T, k, order=None, lemmas=(), perms=(), forced=(), comments=()):
    D = list(D)
    Dset = set(D)
    cnf = CNF()
    X = {p: cnf.new() for p in D}
    Y = {}
    for t in T:
        lits = []
        for p in D:
            q = (t[0] - p[0], t[1] - p[1])
            if q not in Dset or q < p:
                continue
            if q == p:
                lits.append(X[p])
            else:
                if (p, q) not in Y:
                    y = cnf.new()
                    Y[(p, q)] = y
                    cnf.add([-y, X[p]]); cnf.add([-y, X[q]])
                lits.append(Y[(p, q)])
        if not lits:
            raise ValueError("target %s not coverable" % (t,))
        cnf.add(lits)
    for p in forced:
        cnf.add([X[p]])
    order = list(order) if order else sorted(D)
    R = counter(cnf, [X[p] for p in order], k)
    n = len(order)
    if n >= k + 1:
        cnf.add([-R[n][k + 1]])
    for S, m in lemmas:
        S = [p for p in order if p in set(S)]
        if m <= 0:
            continue
        if m > len(S):
            cnf.add([])  # trivially unsat
            continue
        Rs = counter(cnf, [X[p] for p in S], m)
        cnf.add([Rs[len(S)][m]])
    for g in perms:
        lex_leader(cnf, X, D, g, order)
    hdr = ["pab: |D|=%d |T|=%d k=%d lemmas=%d perms=%d" % (len(D), len(T), k, len(lemmas), len(perms))]
    hdr += ["xvar %d %d %d" % (X[p], p[0], p[1]) for p in D]
    cnf.write_comments = list(comments) + hdr
    return cnf, X


def lex_leader(cnf, X, D, g, order):
    """Require x <=lex x o g over the given order (x_p in order, compared
    with x_{g(p)}).  Sound for any permutation g of D that maps the solution
    set onto itself: the lex-min element of each orbit satisfies it.
    Standard encoding: e_i = 'equal on first i positions'."""
    pairs = [(X[p], X[g[p]]) for p in order if g[p] != p]
    # drop redundant: if we compare (a,b) and later (b,a) it is still fine.
    e_prev = None  # True
    for a, b in pairs:
        # e_prev -> (a <= b) i.e. e_prev -> (-a or b)
        if e_prev is None:
            cnf.add([-a, b])
        else:
            cnf.add([-e_prev, -a, b])
        e = cnf.new()
        # e -> e_prev and (a == b); only the direction e <- needed for soundness
        # we need: (e_prev and a==b) -> e
        if e_prev is None:
            cnf.add([e, a, b]); cnf.add([e, -a, -b])
        else:
            cnf.add([-e_prev, e, a, b]); cnf.add([-e_prev, e, -a, -b])
        e_prev = e


def rect(sx, sy):
    return [(x, y) for x in range(sx + 1) for y in range(sy + 1)]


def verify(A, T):
    S = set()
    A = list(A)
    for a in A:
        for b in A:
            S.add((a[0] + b[0], a[1] + b[1]))
    return all(t in S for t in T)


def parse_model(path):
    vals = set()
    status = None
    with open(path) as f:
        for line in f:
            if line.startswith("s "):
                status = line.split()[1]
            elif line.startswith("v "):
                for v in line.split()[1:]:
                    v = int(v)
                    if v > 0:
                        vals.add(v)
    return status, vals
