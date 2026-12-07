"""Exact certificate: Q5.3 counterexample in the class of 5-regular graphs on 14 vertices (v=14, b=35, r=5)."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from exact import parse, analyse, walks
from fractions import Fraction as F
G = "M??E@c}NeYXg}?|??"   # unique lexicographically earliest walk sequence (exhaustive geng search)
H = "M?AEFBo}BwFoFoBw?"   # unique A-optimal 5-regular graph on 14 vertices (exhaustive geng search)
for name, g in (("G (earliest)", G), ("H (A-optimal)", H)):
    A = parse(g); n = len(A)
    assert all(sum(row) == 5 for row in A) and all(A[i][i] == 0 for i in range(n))
    a = analyse(A); W = walks(A, n)
    girth_tri = W[1] == 0
    print(name, g)
    print("   sum R_ij =", a['sumR'], "=", float(a['sumR']), " tr L^+ =", a['sumR'] / n, " spanning trees =", a['tau'])
    print("   W2..W14 =", W)
    globals()[name[0]] = (a, W)
aG, WG = globals()['G']; aH, WH = globals()['H']
k = next(i for i in range(len(WG)) if WG[i] != WH[i])
print(f"first difference at W{k+2}: G has {WG[k]}, H has {WH[k]}  -> G is lexicographically earlier: {WG[k] < WH[k]}")
print("A-difference sumR(G) - sumR(H) =", aG['sumR'] - aH['sumR'], "=", float(aG['sumR'] - aH['sumR']))
assert WG[k] < WH[k] and aG['sumR'] > aH['sumR']
print("Q5.3 FAILS: the earliest-sequence design is not A-optimal among equireplicate designs.")
