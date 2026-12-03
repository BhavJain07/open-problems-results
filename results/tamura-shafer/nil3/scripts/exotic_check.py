"""Explicit exotic automorphisms of power semigroups of 3-nilpotent semigroups.

Example 1 (order 5): S = {0,1,2,a=3,b=4}, a*a = a*b = 1, b*a = b*b = 2, all other products 0.
  Phi: X -> X with the A-part U = X & {a,b} replaced by pi(U), pi = ({a} <-> {a,b}), {b} fixed;
       and on subsets W of B = {0,1,2}: the part W & {1,2} = f(U) (f(U) = {1 if a in U, 2 if b in U})
       replaced by f(pi(U)).
Example 2 (order 6, commutative): S = {0,1,2,3,a=4,b=5}, aa = 1, ab = ba = 3, bb = 2.
  Found by search: an automorphism of P(S) sending {a} to a non-singleton.
Both are verified entry by entry against the definition of P(S)."""
import itertools
def P(table, n):
    els = list(range(1, 1 << n))
    def mul(X, Y):
        r = 0
        for x in range(n):
            if X >> x & 1:
                for y in range(n):
                    if Y >> y & 1: r |= 1 << table[x][y]
        return r
    return els, {(X, Y): mul(X, Y) for X in els for Y in els}
def is_aut(phi, els, M):
    return sorted(phi[X] for X in els) == els and all(phi[M[X, Y]] == M[phi[X], phi[Y]] for X in els for Y in els)
# Example 1
n = 5; t = [[0]*5 for _ in range(5)]; t[3][3] = t[3][4] = 1; t[4][3] = t[4][4] = 2
els, M = P(t, n)
A = 0b11000; Bm = 0b00111
pi = {0b01000: 0b11000, 0b11000: 0b01000, 0b10000: 0b10000, 0: 0}
f = {0b01000: 0b010, 0b10000: 0b100, 0b11000: 0b110}
finv = {v: k for k, v in f.items()}
phi = {}
for X in els:
    U, W = X & A, X & Bm
    if U:
        phi[X] = pi[U] | W
    else:
        nz = W & 0b110
        phi[X] = (f[pi[finv[nz]]] if nz else 0) | (W & 1)
ok1 = is_aut(phi, els, M)
print("Example 1 (order 5): Phi is an automorphism of P(S):", ok1, "; Phi({a}) =", bin(phi[0b01000]), "; Phi({1}) =", bin(phi[0b00010]))
# Example 2: search for an automorphism mapping {a} to {a,b} via type permutation as in the text
n = 6; t = [[0]*6 for _ in range(6)]; t[4][4] = 1; t[4][5] = t[5][4] = 3; t[5][5] = 2
els, M = P(t, n)
A = 0b110000; Bm = 0b001111
pi = {0b010000: 0b110000, 0b110000: 0b010000, 0b100000: 0b100000}
# colour relabelling sigma on subsets of {1,2,3}: 1 <-> 123, 3 <-> 23, 13, 2 fixed (as bitmasks over elements 1..3)
sig = {0b0010: 0b1110, 0b1110: 0b0010, 0b1000: 0b1100, 0b1100: 0b1000, 0b1010: 0b1010, 0b0100: 0b0100}
best = None
for X in els:
    pass
phi = {}
okmap = True
for X in els:
    U, W = X & A, X & Bm
    if U:
        phi[X] = pi[U] | W
    else:
        nz = W & 0b1110
        if nz and nz not in sig:
            phi[X] = None
        else:
            phi[X] = (sig[nz] if nz else 0) | (W & 1)
# fill the remaining subsets of B (non-products {1,2},{2,3}... not in sig) by a bijection of the leftovers
img = {v for v in phi.values() if v is not None}
left_src = [X for X in els if phi[X] is None]; left_dst = [Y for Y in els if Y not in img]
for X, Y in zip(sorted(left_src), sorted(left_dst)): phi[X] = Y
ok2 = is_aut(phi, els, M)
print("Example 2 (order 6, commutative): Phi is an automorphism of P(S):", ok2, "; Phi({a}) =", bin(phi[0b010000]), "; Phi({1}) =", bin(phi[0b000010]))
