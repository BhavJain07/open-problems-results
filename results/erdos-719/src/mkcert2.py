#!/usr/bin/env python3
"""Independent CNF generator for threshold statements S(n,m,k):
   "every 3-graph on [n] with at least m edges contains k pairwise edge-disjoint K_4^3".

Input: a cut file (one k-packing of K_n^3 per line, 4-sets written a.b.c.d), as produced by cegar2.
Output: a CNF that is satisfiable if S(n,m,k) fails.
  * variables x_t for the C(n,3) triples;
  * "sum x = m" via a totalizer (both directions).  Exactly m is WLOG: deleting edges from a
    violating G keeps it violating (nu cannot increase), so a violator with exactly m edges exists;
  * for each listed packing P (checked here: >= k distinct 4-sets pairwise sharing <= 2 points):
      "at most k-1 blocks of P lie in G"  (a clause if |P| = k, else y-variables + totalizer);
  * lex-leader symmetry breaking  x <=_lex x o (a b)  for every transposition (a b).
Soundness: if G violates S(n,m,k), its lexicographically least relabelling G' also does; G' has
>= m edges, contains no listed packing (it has no k-packing at all) and satisfies every
lex-leader constraint, so the CNF is satisfiable.  Hence UNSAT proves S(n,m,k).
Shares no code with cegar2.cpp.
Usage: mkcert2.py n m k cutfile out.cnf [k4max]
"""
import sys
from itertools import combinations


def main():
    n, m, k = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    cutfile, out = sys.argv[4], sys.argv[5]
    K4MAX = int(sys.argv[6]) if len(sys.argv) > 6 else -1
    T = list(combinations(range(n), 3))
    x = {t: i + 1 for i, t in enumerate(T)}
    top = [len(T)]
    cls = []

    def fresh():
        top[0] += 1
        return top[0]

    def totalizer(lits):
        if len(lits) == 1:
            return list(lits)
        h = len(lits) // 2
        A, B = totalizer(lits[:h]), totalizer(lits[h:])
        R = [fresh() for _ in range(len(A) + len(B))]
        for i in range(len(A) + 1):
            for j in range(len(B) + 1):
                if i + j >= len(R):
                    continue
                c = [-R[i + j]]          # count(A) <= i and count(B) <= j  ->  count < i+j+1
                if i < len(A):
                    c.append(A[i])
                if j < len(B):
                    c.append(B[j])
                cls.append(c)
        for i in range(len(A) + 1):
            for j in range(len(B) + 1):
                if i + j == 0:
                    continue
                c = [R[i + j - 1]]           # count(A) >= i and count(B) >= j  ->  count >= i+j
                if i > 0:
                    c.append(-A[i - 1])
                if j > 0:
                    c.append(-B[j - 1])
                cls.append(c)
        return R

    ycache = {}

    def yv(q):  # y_q true whenever all four triples of q are present
        if q not in ycache:
            y = fresh()
            ycache[q] = y
            cls.append([y] + [-x[t] for t in combinations(q, 3)])
        return ycache[q]

    def tot_lower(lits):  # out[j-1] forced true whenever >= j inputs are true
        if len(lits) == 1:
            return list(lits)
        h = len(lits) // 2
        A, B = tot_lower(lits[:h]), tot_lower(lits[h:])
        R = [fresh() for _ in range(len(A) + len(B))]
        for i in range(len(A) + 1):
            for j in range(len(B) + 1):
                if i + j == 0:
                    continue
                c = [R[i + j - 1]]
                if i > 0:
                    c.append(-A[i - 1])
                if j > 0:
                    c.append(-B[j - 1])
                cls.append(c)
        return R

    if m > len(T):
        cls.append([])
    elif m > 0:
        R = totalizer([x[t] for t in T])
        cls.append([R[m - 1]])
        if m < len(T):
            cls.append([-R[m]])   # WLOG exactly m edges (nu is monotone under edge deletion)

    if K4MAX >= 0:   # at most K4MAX copies of K_4^3 (justified by the averaging lemma, see WRITEUP)
        L = tot_lower([yv(q) for q in combinations(range(n), 4)])
        if K4MAX < len(L):
            cls.append([-L[K4MAX]])

    seen, ncuts = set(), 0
    for line in open(cutfile):
        toks = line.split()
        if not toks:
            continue
        P = []
        for tk in toks:
            q = tuple(int(v) for v in tk.split('.'))
            if len(q) != 4 or list(q) != sorted(set(q)) or q[0] < 0 or q[-1] >= n:
                raise SystemExit('bad 4-set %s' % tk)
            P.append(q)
        if len(set(P)) != len(P) or len(P) < k:
            raise SystemExit('bad packing size: %s' % line)
        for a, b in combinations(P, 2):
            if len(set(a) & set(b)) > 2:
                raise SystemExit('not a packing: %s %s' % (a, b))
        key = frozenset(P)
        if key in seen:
            continue
        seen.add(key)
        ncuts += 1
        if len(P) == k:
            cls.append([-x[t] for q in P for t in combinations(q, 3)])
        else:
            # at most k-1 blocks of P lie in G (any k of them would be a k-packing of G)
            L = tot_lower([yv(q) for q in P])
            cls.append([-L[k - 1]])

    for a, b in combinations(range(n), 2):
        sw = {a: b, b: a}
        eq = None
        for t in T:
            s = tuple(sorted(sw.get(v, v) for v in t))
            if s == t:
                continue
            u, w = x[t], x[s]
            g = [] if eq is None else [-eq]
            cls.append(g + [-u, w])
            e = fresh()
            cls.append(g + [u, w, e])
            cls.append(g + [-u, -w, e])
            eq = e

    with open(out, 'w') as f:
        f.write('p cnf %d %d\n' % (top[0], len(cls)))
        for c in cls:
            f.write(' '.join(map(str, c)) + ' 0\n')
    print('S(n=%d,m=%d,k=%d): cuts=%d vars=%d clauses=%d' % (n, m, k, ncuts, top[0], len(cls)))


if __name__ == '__main__':
    main()
