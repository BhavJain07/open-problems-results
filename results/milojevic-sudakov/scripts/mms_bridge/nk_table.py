# N_k = least N > 3k with C(N-3,k) >= C(N-1,k-1)  (HS Conjecture 2 / MS's 3-negatives family).
# For 3k < n < N_k the vector 3^{n-3}(-(n-3))^3 has C(n-3,k) < C(n-1,k-1) nonnegative k-sums,
# so MMS(n,k) FAILS there; this vector is (projectively) a colour-class vector y >= 0.
from math import comb
from fractions import Fraction
rows=[]; first=None
for k in range(2,401):
    N=3*k+1
    while comb(N-3,k) < comb(N-1,k-1): N+=1
    # also confirm every n in (3k, N) is a counterexample (monotone check)
    assert all(comb(n-3,k) < comb(n-1,k-1) for n in range(3*k+1,N))
    rows.append((k,N,N-3*k))
    if first is None and N>3*k+2: first=k
print("k, N_k, N_k-3k (selected):")
for k,N,c in rows:
    if k<=12 or k in (15,20,25,30,40,50,75,100,150,200,300,400) or (first and k in range(first-1,first+2)):
        print(k,N,c, round(N/k,4))
print("first k with N_k > 3k+2:", first)
# alpha: real root of (a-1)^3=a^2
import numpy as np
r=[x.real for x in np.roots([1,-4,3,-1]) if abs(x.imag)<1e-12]; print("alpha =",r)
