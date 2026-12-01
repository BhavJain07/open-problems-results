"""Exact (rational-arithmetic) certificate for the best configurations in best.json.

For each n: round coordinates to rationals (denominator 10^12), compute exactly
m = min squared distance and M = max squared distance, so that after scaling by 1/sqrt(m)
the set is 1-separated with squared diameter exactly M/m. This certifies the UPPER BOUND
D(n)^2 <= M/m (not optimality).  It also counts unit triangles robustly (pairs within 1e-6
of the minimum) and reports, for each rattler (a point with no distance within 1e-6 of
min or max), its exact slack, i.e. min(d_min(p)^2/m - 1, M/m - d_max(p)^2/m).
Positive slack means that point moves freely in an open disc, for this rational set.

Usage: python certify.py best.json [more.json] > certificates.txt
"""
import sys, json
from fractions import Fraction as F

def run(path):
    B = json.load(open(path))
    for n in sorted(B, key=int):
        cfg = B[n]["configs"][0]
        P = [(F(round(x * 10**12), 10**12), F(round(y * 10**12), 10**12)) for x, y in cfg["pts"]]
        N = len(P)
        d2 = {}
        for i in range(N):
            for j in range(i + 1, N):
                d2[i, j] = d2[j, i] = (P[i][0] - P[j][0]) ** 2 + (P[i][1] - P[j][1]) ** 2
        m = min(d2.values()); M = max(d2.values())
        r = M / m
        # rigorous decimal upper bound for M/m
        ub = F(int(r * 10**9) + 1, 10**9)
        tolm = m * F(1, 10**6); tolM = M * F(1, 10**6)
        rattlers = []
        for p in range(N):
            ds = [d2[p, q] for q in range(N) if q != p]
            lo, hi = min(ds), max(ds)
            if lo - m > tolm and M - hi > tolM:
                slack = min(lo / m - 1, (M - hi) / m)
                rattlers.append((p, float(slack)))
        contact = {(i, j) for (i, j), v in d2.items() if v - m <= tolm}
        tri = sum(1 for i in range(N) for j in range(i + 1, N) for k in range(j + 1, N)
                  if (i, j) in contact and (i, k) in contact and (j, k) in contact)
        print(f"n={n:>2} certified D^2 <= {float(ub):.9f}  (exact M/m = {float(r):.12f})  "
              f"unit-triangles(1e-6)={tri}  strict-rattlers={len(rattlers)} "
              + " ".join(f"p{p}:slack={s:.4f}" for p, s in rattlers))

for f in sys.argv[1:]:
    run(f)
