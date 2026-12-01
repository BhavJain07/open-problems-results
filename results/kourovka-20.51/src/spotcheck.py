"""(1) Re-verify a random sample of the (t,n) records with n>=61 from cover.c using sympy
(t prime, P=n(t-n)+1 prime, and n minimal).  (2) Brute-force k for the non-diagonal
norm-form family Z[w]/(alpha) x| C3 (w acting by the companion matrix of x^2+x+1) for
inert alpha (A = (Z/r)^2, r = 2 mod 3), checking k = (N(alpha)+8)/3."""
import gzip, random, sys
from sympy import isprime
random.seed(2026)
bad = 0; tot = 0
for fn in ["results/list_a.txt.gz", "results/list_b.txt.gz"]:
    lines = gzip.open(fn, "rt").read().split("\n")
    lines = [l for l in lines if l.strip()]
    for l in random.sample(lines, 1500):
        t, n = map(int, l.split()); tot += 1
        ok = isprime(t) and isprime(n*(t-n)+1) and all(not isprime(m*(t-m)+1) for m in range(3, n, 2))
        bad += not ok
print(f"sampled records: {tot}, failures: {bad}")
def k_semidirect(r):
    # A = (Z/r)^2, sigma(x,y) = (-y, x-y)  (companion of x^2+x+1), G = A x| <sigma>
    def act(i, v):
        x, y = v
        for _ in range(i % 3): x, y = (-y) % r, (x - y) % r
        return (x, y)
    els = [((x, y), i) for x in range(r) for y in range(r) for i in range(3)]
    def mul(g, h):
        (a, i), (b, j) = g, h
        sb = act(i, b)
        return (((a[0]+sb[0]) % r, (a[1]+sb[1]) % r), (i+j) % 3)
    comm = sum(1 for g in els for h in els if mul(g, h) == mul(h, g))
    return comm // len(els)
for r in [5, 11, 17]:
    k = k_semidirect(r)
    print(f"r={r}: |A|={r*r}, k={k}, predicted (N+8)/3={(r*r+8)//3}", "OK" if k == (r*r+8)//3 else "FAIL")
