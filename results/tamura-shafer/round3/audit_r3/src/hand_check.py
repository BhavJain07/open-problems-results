# Independent small check of Lemma 1 / Prop 2 / Thm 3 on the paper's order-5 exotic example.
# S = {0,1,2,a,b}, aa=ab=1, ba=bb=2, all else 0.  Elements coded 0,1,2,3(a),4(b).
from itertools import combinations
n = 5; z = 0
T = [[0]*n for _ in range(n)]
T[3][3] = T[3][4] = 1; T[4][3] = T[4][4] = 2
subs = [frozenset(c) for r in range(1, n+1) for c in combinations(range(n), r)]
def mul(X, Y, TT=T): return frozenset(TT[x][y] for x in X for y in Y)
cols = {mul(X, Y) for X in subs for Y in subs}
Z = frozenset([0])
# Phi from the paper (Example ex:exotic)
A = frozenset([3, 4]); B = frozenset([0, 1, 2])
pi = {frozenset([3]): frozenset([3, 4]), frozenset([3, 4]): frozenset([3]), frozenset([4]): frozenset([4])}
f = lambda U: frozenset(([1] if 3 in U else []) + ([2] if 4 in U else []))
finv = {f(U): U for U in pi}
def Phi(X):
    U, W = X & A, X & B
    if U: return pi[U] | W
    if W == Z: return Z
    core = W - {0}
    img = f(pi[finv[core]]) if core else frozenset()
    return img | (W & {0})
img = [Phi(X) for X in subs]
assert len(set(img)) == len(subs), "not bijective"
bad = sum(1 for X in subs for Y in subs if Phi(mul(X, Y)) != mul(Phi(X), Phi(Y)))
print("Phi automorphism violations:", bad, " Phi({a})=", sorted(Phi(frozenset([3]))), " Phi({1})=", sorted(Phi(frozenset([1]))))
# Prop 2: z-type preserved on colours
print("Prop2 violations:", sum(1 for C in cols if (0 in C) != (0 in Phi(C))))
# Lemma 1 (a): X containing z -> all N_P(X) even for P != Z; (b) sum over z-free P = 2^|R(X)|-1
def N(P, X): return sum(1 for Y in subs if mul(X, Y) == P)
for X in [frozenset([3, 0]), frozenset([3, 4, 0]), frozenset([3, 1])]:
    print("X=", sorted(X), {tuple(sorted(P)): N(P, X) for P in cols if N(P, X)})
for X in [frozenset([3]), frozenset([4]), frozenset([3, 4])]:
    R = [y for y in range(n) if 0 not in mul(X, [y])]
    s = sum(N(P, X) for P in cols if 0 not in P)
    print("X=", sorted(X), "R(X)=", R, "sum_zfree=", s, "2^|R|-1=", 2**len(R)-1, {tuple(sorted(P)): N(P, X) for P in cols if N(P, X)})
# Thm 3: shadow S-bar with p0 = 1, psibar = Phi off P(N), identity on P(N)
TB = [[0 if T[x][y] == 0 else 1 for y in range(n)] for x in range(n)]
pb = lambda X: Phi(X) if X & A else X
print("Thm3 violations:", sum(1 for X in subs for Y in subs if pb(mul(X, Y, TB)) != mul(pb(X), pb(Y), TB)))
# Thm 4: support class {a,b}; P({a,b}) mapped onto itself
print("Thm4: Phi(P({a,b})) =", sorted(sorted(Phi(U)) for U in pi))
