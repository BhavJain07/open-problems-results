#!/usr/bin/env python3
"""Independent CNF generator for the Erdos #719 (r=3) certificate.

Reads a list of packings of K_n^3 (one per line, 4-sets written a.b.c.d) and writes a CNF
that is satisfiable whenever some 3-graph G on [n] has  m(G) - 3*nu(G) >= T+1.

Soundness (if the CNF is UNSAT then no such G exists):
  * validate(): every line is checked to be a packing (distinct 4-sets, pairwise |Q cap Q'| <= 2).
  * Take such G, replace it by the lexicographically least relabelling (still a solution).
    Set x_e = [e in G], y_Q = [Q subset G], counters to their intended values.
  * For a packing P, {Q in P : Q subset G} is a packing of G, so m - 3*#{Q in P: Q subset G} >= T+1.
  * The lex-least relabelling satisfies x <=_lex x o (a b) for every transposition.
This file shares no code with cegar.cpp. The encoding is a totalizer (cegar.cpp uses a sequential counter).
Usage: mkcert.py n T cutfile out.cnf [tprev1,tprev2,...|''] [mmin]
"""
import sys
from itertools import combinations


def main():
    n, T = int(sys.argv[1]), int(sys.argv[2])
    cutfile, out = sys.argv[3], sys.argv[4]
    # optional: TPREV = comma list of the (already certified) values max f on n-1, n-2, ... vertices
    TPREV = [int(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 and sys.argv[5] else []
    MMIN = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    triples = list(combinations(range(n), 3))
    quads = list(combinations(range(n), 4))
    clauses = []
    nv = [0]

    def var():
        nv[0] += 1
        return nv[0]

    x = {t: var() for t in triples}
    y = {q: var() for q in quads}
    for q in quads:
        fs = [tuple(sorted(set(q) - {v})) for v in q]
        for f in fs:
            clauses.append([-y[q], x[f]])
        clauses.append([y[q]] + [-x[f] for f in fs])

    # Totalizer over all x, "upper" direction: out[k-1] true  ==>  at least k inputs true.
    def tot_upper(lits):
        if len(lits) == 1:
            return [lits[0]]
        h = len(lits) // 2
        A, B = tot_upper(lits[:h]), tot_upper(lits[h:])
        R = [var() for _ in range(len(A) + len(B))]
        # if A has <= i and B has <= j then R has <= i+j:  -R[i+j] v A[i] v B[j]
        for i in range(len(A) + 1):
            for j in range(len(B) + 1):
                if i + j >= len(R):
                    continue
                c = [-R[i + j]]
                if i < len(A):
                    c.append(A[i])
                if j < len(B):
                    c.append(B[j])
                clauses.append(c)
        return R

    def tot_lower(lits):
        """out[k-1] forced true whenever at least k inputs are true."""
        if len(lits) == 1:
            return [lits[0]]
        h = len(lits) // 2
        A, B = tot_lower(lits[:h]), tot_lower(lits[h:])
        R = [var() for _ in range(len(A) + len(B))]
        for i in range(len(A) + 1):
            for j in range(len(B) + 1):
                if i + j == 0:
                    continue
                c = [R[i + j - 1]]
                if i > 0:
                    c.append(-A[i - 1])
                if j > 0:
                    c.append(-B[j - 1])
                clauses.append(c)
        return R

    S = tot_upper([x[t] for t in triples])
    N = len(triples)

    def atleast(k):  # list of literals forming a clause meaning "sum x >= k" (empty = false)
        if k <= 0:
            return None  # trivially true
        if k > N:
            return []
        return [S[k - 1]]

    c0 = atleast(T + 1)
    clauses.append(c0)
    if MMIN > 0:  # optional lower bound m >= MMIN, justified outside this file (see WRITEUP)
        clauses.append(atleast(MMIN))

    seen = set()
    ncuts = 0
    for line in open(cutfile):
        toks = line.split()
        if not toks:
            continue
        P = []
        for tk in toks:
            q = tuple(int(v) for v in tk.split('.'))
            assert len(q) == 4 and list(q) == sorted(set(q)) and q[-1] < n and q[0] >= 0, tk
            P.append(q)
        assert len(set(P)) == len(P)
        for a, b in combinations(P, 2):
            assert len(set(a) & set(b)) <= 2, ("not a packing", a, b)
        key = tuple(sorted(P))
        if key in seen:
            continue
        seen.add(key)
        ncuts += 1
        L = tot_lower([y[q] for q in P])
        for j in range(1, len(P) + 1):
            c = atleast(T + 1 + 3 * j)
            if c is None:
                continue
            clauses.append([-L[j - 1]] + c)

    # vertex-deletion constraints (valid if the statement is already established on n-|S| vertices):
    # f(G) <= e_S(G) + f(G-S) <= e_S(G) + tprev[|S|], so a counterexample has e_S >= T+1-tprev[|S|].
    for k, tk in enumerate(TPREV, start=1):
        for Sset in combinations(range(n), k):
            lits = [x[t] for t in triples if set(t) & set(Sset)]
            need = T + 1 - tk
            if need <= 0:
                continue
            if need > len(lits):
                clauses.append([])
                continue
            R = tot_upper(lits)
            clauses.append([R[need - 1]])

    # lex-leader for transpositions: x <=_lex x o (a b), triples ordered lexicographically
    for a, b in combinations(range(n), 2):
        def img(t):
            return tuple(sorted(b if v == a else a if v == b else v for v in t))
        prefix_eq = None  # None == constant true
        for t in triples:
            s = img(t)
            if s == t:
                continue
            u, w = x[t], x[s]
            pre = [] if prefix_eq is None else [-prefix_eq]
            clauses.append(pre + [-u, w])          # equal prefix -> u <= w
            e = var()
            clauses.append(pre + [u, w, e])        # equal prefix and u=w=0 -> still equal
            clauses.append(pre + [-u, -w, e])      # equal prefix and u=w=1 -> still equal
            prefix_eq = e

    with open(out, 'w') as f:
        f.write('p cnf %d %d\n' % (nv[0], len(clauses)))
        for c in clauses:
            f.write(' '.join(map(str, c)) + ' 0\n')
    print('n=%d T=%d cuts=%d vars=%d clauses=%d' % (n, T, ncuts, nv[0], len(clauses)))


if __name__ == '__main__':
    main()
