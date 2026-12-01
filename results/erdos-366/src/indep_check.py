"""Independent cross-check (shares no code with search366.c).
Enumerates all 3-full m <= 10^E by depth-first search over prime powers p^e (e >= 3) and decides
whether m-1 and m+1 are powerful by complete factorisation (sympy.factorint).
Prints cumulative 3-full counts at each power of 10 and every hit."""
import sys
from sympy import primerange, factorint
E = int(sys.argv[1]); X = 10**E
P = list(primerange(2, int(round(X ** (1/3))) + 2))
ms = []
def dfs(i, m):
    ms.append(m)
    for j in range(i, len(P)):
        p = P[j]
        q = m * p**3
        if q > X: break
        while q <= X:
            dfs(j + 1, q)
            q *= p
dfs(0, 1)
ms.sort()
def powerful(x):
    return x >= 1 and all(e >= 2 for e in factorint(x).values())
counts = {k: sum(1 for m in ms if m <= 10**k) for k in range(E + 1)}
print("cumulative 3-full counts:", [counts[k] for k in range(E + 1)])
for m in ms:
    for d in (-1, 1):
        x = m + d
        if x >= 1 and powerful(x):
            print("HIT", m, d, factorint(m), factorint(x))
print("done", len(ms), "3-full numbers checked")
