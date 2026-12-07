#!/usr/bin/env python3
"""CNF encoding of "a 3 x L exponent matrix with girth >= 8 exists mod p",
written independently of g3.c, for cross-checking non-existence with
CaDiCaL + LRAT + cake_lpr.

Variables: one-hot X[j][v], Y[j][v] for columns j=1..L-1 (column 0 and row 0
are zero), and Z[j][v] <-> (Y[j]-X[j] = v), encoded by clauses.
Constraints (with x_0 = y_0 = z_0 = 0):
  4-cycles: x_j distinct, y_j distinct, z_j distinct (j = 0..L-1)
  6-cycles: for distinct columns i,j,k: x_i + z_k != y_j
Symmetry breaking (only for prime p, where every nonzero value is a unit):
  x_1 = 1 and x_1 < x_2 < ... < x_{L-1} (as integers), which is sound by the
  translation + row permutation + unit scaling + column permutation argument
  in RESULT.md (branch U; branch N is empty for prime p).
Usage: sat3.py L p > f.cnf
"""
import sys

L, p = int(sys.argv[1]), int(sys.argv[2])
prime = p > 1 and all(p % d for d in range(2, int(p ** 0.5) + 1))
nv = 0
def new():
    global nv
    nv += 1
    return nv
X = [[None] * p for _ in range(L)]
Y = [[None] * p for _ in range(L)]
Z = [[None] * p for _ in range(L)]
for j in range(1, L):
    for v in range(p):
        X[j][v] = new(); Y[j][v] = new(); Z[j][v] = new()
cl = []
def onehot(V):
    cl.append(list(V))
    for a in range(len(V)):
        for b in range(a + 1, len(V)):
            cl.append([-V[a], -V[b]])
for j in range(1, L):
    onehot(X[j]); onehot(Y[j]); onehot(Z[j])
    for a in range(p):
        for b in range(p):
            cl.append([-X[j][a], -Y[j][b], Z[j][(b - a) % p]])
# value of coordinate as literal-or-constant
def lit(T, j, v):
    if j == 0:
        return True if v == 0 else False
    return T[j][v]
def clause(*items):
    """items: literals (int, meaning 'this is true') or bool constants;
    add clause NOT(all items)."""
    c = []
    for it in items:
        if it is False:
            return
        if it is True:
            continue
        c.append(-it)
    cl.append(c)
for T in (X, Y, Z):
    for i in range(L):
        for j in range(i + 1, L):
            for v in range(p):
                clause(lit(T, i, v), lit(T, j, v))
for i in range(L):
    for j in range(L):
        for k in range(L):
            if len({i, j, k}) < 3:
                continue
            for a in range(p):
                for c in range(p):
                    clause(lit(X, i, a), lit(Z, k, c), lit(Y, j, (a + c) % p))
if prime:
    cl.append([X[1][1]])
    for j in range(1, L - 1):
        for a in range(p):
            for b in range(a + 1):
                cl.append([-X[j][a], -X[j + 1][b]])
else:
    sys.stderr.write("composite p: no symmetry breaking\n")
print(f"p cnf {nv} {len(cl)}")
out = sys.stdout
for c in cl:
    out.write(" ".join(map(str, c)) + " 0\n")
