"""CNF for the depth-2 relaxation of a binary digital (t,m,s)-net with fixed first rows.

Given level-0 vectors h_1..h_s in F2^m (first rows of the generator matrices),
variables are the bits of the second rows v_j = c_j^(1) in F2^m (no normalisation,
no symmetry breaking).  The net condition restricted to compositions with all parts
<= 2 says: for every nonempty J (chains using 2 rows) and every set of other chains
using 1 row, with 2|J| + #others <= k, the selected rows are independent.  Since the
level-0 part is already independent (checked here), this is equivalent to
      sum_{j in J} v_j  notin  S_J := span{h_j : j in J} + {sums of <= k-2|J| of h_i, i notin J}.
Encoding: for |J| >= 2 auxiliary y_J = XOR_{j in J} v_j (Tseitin, built as a chain of
2-input XORs), and for each u in S_J the clause  OR_b (y_J[b] != u[b]).

Usage: python3 cnf_depth2.py cfgfile index out.cnf
Every net with these first rows gives a satisfying assignment, so UNSAT => no net.
"""
import sys
from itertools import combinations


def rank(vs):
    b = []
    for v in vs:
        for x in b:
            v = min(v, v ^ x)
        if v:
            b.append(v)
    return len(b)


def main():
    cfgfile, idx, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    lines = open(cfgfile).read().split('\n')
    t, m, s = map(int, lines[0].split())
    k = m - t
    H = list(map(int, lines[2 + idx].split()))
    assert len(H) == s
    # level-0 check: every k first rows independent
    for r in range(1, min(k, s) + 1):
        for c in combinations(range(s), r):
            assert rank([H[i] for i in c]) == r, "level 0 invalid"
    nv = [0]
    def new():
        nv[0] += 1
        return nv[0]
    V = [[new() for _ in range(m)] for _ in range(s)]
    clauses = []
    xor_cache = {}
    def xor_bits(a, b):
        key = (min(a, b), max(a, b))
        if key in xor_cache:
            return xor_cache[key]
        z = new()
        clauses.extend([[-z, a, b], [-z, -a, -b], [z, -a, b], [z, a, -b]])
        xor_cache[key] = z
        return z
    def sums_upto(vecs, b):
        res = {0}
        cur = {0: None}
        # all sums of <= b distinct vectors from vecs
        for r in range(1, b + 1):
            for c in combinations(vecs, r):
                x = 0
                for v in c:
                    x ^= v
                res.add(x)
        return res
    for jsz in range(1, k // 2 + 1):
        budget = k - 2 * jsz
        for J in combinations(range(s), jsz):
            spanJ = {0}
            for j in J:
                spanJ |= {x ^ H[j] for x in spanJ}
            others = [H[i] for i in range(s) if i not in J]
            S = {a ^ b for a in spanJ for b in sums_upto(others, budget)}
            # y = XOR of V[j] over J
            y = list(V[J[0]])
            for j in J[1:]:
                y = [xor_bits(y[b], V[j][b]) for b in range(m)]
            for u in S:
                clauses.append([(-y[b] if (u >> b) & 1 else y[b]) for b in range(m)])
    with open(out, 'w') as f:
        f.write(f"c depth-2 relaxation t={t} m={m} s={s} cfg={idx} H={H}\n")
        f.write(f"p cnf {nv[0]} {len(clauses)}\n")
        for cl in clauses:
            f.write(' '.join(map(str, cl)) + ' 0\n')
    print(f"cfg {idx}: vars {nv[0]} clauses {len(clauses)}")


if __name__ == '__main__':
    main()
