"""Analyse optimiser output: for each n, the best configurations, their unit-triangle
counts, rattler/free points (first-order LP test), and distinct near-tied optima.

Usage: python analyse.py runs/*.jsonl > analysis.txt ; also writes best.json
"""
import sys, json
import numpy as np
from scipy.optimize import linprog

TOL = 1e-6

def stats(P):
    n = len(P)
    d = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1))
    iu = np.triu_indices(n, 1)
    mn = d[iu].min(); P = P / mn; d = d / mn
    D = d[iu].max()
    contact = (np.abs(d - 1) < TOL) & ~np.eye(n, dtype=bool)
    diam = (np.abs(d - D) < TOL * D) & ~np.eye(n, dtype=bool)
    tris = []
    for i in range(n):
        for j in range(i + 1, n):
            if contact[i, j]:
                for k in range(j + 1, n):
                    if contact[i, k] and contact[j, k]:
                        tris.append((i, j, k))
    tri = len(tris)
    free = []
    for p in range(n):
        A = []
        for q in range(n):
            if contact[p, q]:   # want v.(P[p]-P[q]) >= eps  ->  -v.(..) + eps <= 0
                A.append(np.r_[-(P[p] - P[q]), 1.0])
            if diam[p, q]:      # want v.(P[p]-P[q]) <= -eps
                A.append(np.r_[(P[p] - P[q]), 1.0])
        if not A:
            free.append(p); continue
        res = linprog(c=[0, 0, -1], A_ub=np.array(A), b_ub=np.zeros(len(A)),
                      bounds=[(-1, 1), (-1, 1), (0, 1)], method="highs")
        if res.status == 0 and -res.fun > 1e-7:
            free.append(p)
    rigid_tri = sum(1 for t in tris if not any(x in free for x in t))
    return dict(rigid_tri=rigid_tri, P=P, D=D, contacts=int(contact.sum() // 2), diampairs=int(diam.sum() // 2),
                tri=tri, free=free, d=d)

def core_fp(s):
    n = len(s["P"])
    keep = [i for i in range(n) if i not in s["free"]]
    d = s["d"][np.ix_(keep, keep)]
    iu = np.triu_indices(len(keep), 1)
    return tuple(np.round(np.sort(d[iu]), 4))

def main():
    by_n = {}
    for f in sys.argv[1:]:
        for line in open(f):
            r = json.loads(line)
            by_n.setdefault(r["n"], []).append(r)
    best_out = {}
    print("n  bestD^2      #tied_cores  contacts diam  unitTri  free_pts  triAvoidingFree   (other tied cores: tri/free)")
    for n in sorted(by_n):
        rs = by_n[n]
        Dbest = min(r["D"] for r in rs)
        tied = [r for r in rs if r["D"] <= Dbest * (1 + 1e-7)]
        cores = {}
        for r in tied:
            s = stats(np.array(r["pts"]))
            fp = core_fp(s)
            if fp not in cores:
                cores[fp] = s
        ss = sorted(cores.values(), key=lambda s: (s["tri"], len(s["free"])))
        s0 = min(ss, key=lambda s: s["D"])
        others = "; ".join(f"{s['tri']}/{len(s['free'])}" for s in ss if s is not s0)
        print(f"{n:2d} {Dbest**2:10.6f}  {len(cores):5d}       {s0['contacts']:4d}  {s0['diampairs']:4d}  {s0['tri']:5d}    {len(s0['free']):3d}   {s0['rigid_tri']:5d}   {others}")
        best_out[n] = {"D": Dbest, "D2": Dbest ** 2,
                       "configs": [{"pts": s["P"].tolist(), "unit_triangles": s["tri"], "unit_triangles_avoiding_free_points": s["rigid_tri"],
                                    "free_points": s["free"], "contacts": s["contacts"],
                                    "diameter_pairs": s["diampairs"]} for s in ss]}
    json.dump(best_out, open("best.json", "w"))

if __name__ == "__main__":
    main()
