"""Seeded basin hopping for larger n: seeds from exact lattice optima (runs/lattice.jsonl)
and from previous best configurations; perturbation = relocate 1-3 points (often the
points on diameter pairs) + small noise, penalty relax, SLSQP polish.

Usage: python opt2.py N0 N1 ITERS SEED OUT [prev.jsonl ...]
"""
import sys, json, time
import numpy as np
from opt import penalty_relax, slsqp, fingerprint

W = np.array([[1.0, 0.0], [0.5, np.sqrt(3) / 2]])

def lattice_seeds(n, rng, k=40):
    recs = [json.loads(l) for l in open("runs/lattice.jsonl")]
    recs = sorted({r["N"]: r for r in recs}.values(), key=lambda r: r["N"])
    good = [r for r in recs if r["M"] >= n][:2]
    seeds = []
    for r in good:
        for S in r["sets"]:
            P = np.array(S, float) @ W
            for _ in range(k // max(1, len(r["sets"]))):
                idx = rng.choice(len(P), n, replace=False)
                seeds.append(P[idx] * rng.uniform(1.0, 1.03) + rng.normal(0, 0.02, (n, 2)))
    return seeds

def perturb(P, D, rng):
    n = len(P)
    X = P - P.mean(0)
    d = np.sqrt(((X[:, None] - X[None]) ** 2).sum(-1))
    diam_pts = np.unique(np.where(d > D - 1e-6)[0])
    k = rng.integers(1, 4)
    pool = diam_pts if (rng.random() < 0.5 and len(diam_pts) >= k) else np.arange(n)
    idx = rng.choice(pool, k, replace=False)
    R = np.sqrt((X ** 2).sum(1)).max()
    ang = rng.uniform(0, 2 * np.pi, k); rad = R * np.sqrt(rng.uniform(0, 1, k))
    X = X + rng.normal(0, rng.uniform(0.0, 0.15), X.shape)
    X[idx] = np.c_[rad * np.cos(ang), rad * np.sin(ang)]
    return penalty_relax(X, R * rng.uniform(0.97, 1.01), iters=200)

def main():
    n0, n1, iters, seed, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    prev = {}
    for f in sys.argv[6:]:
        for l in open(f):
            r = json.loads(l)
            if r["n"] not in prev or r["D"] < prev[r["n"]]["D"]:
                prev[r["n"]] = r
    rng = np.random.default_rng(seed)
    fo = open(out, "a")
    for n in range(n0, n1 + 1):
        t = time.time()
        pool = []  # (D, P)
        for X in lattice_seeds(n, rng):
            P, D = slsqp(X); pool.append((D, P))
        if n in prev:
            P, D = slsqp(np.array(prev[n]["pts"])); pool.append((D, P))
        pool.sort(key=lambda x: x[0])
        found = {}
        for D, P in pool[:10]:
            found[fingerprint(P)] = (D, P)
        best = pool[0][0]
        elite = pool[:5]
        for it in range(iters):
            D0, P0 = elite[rng.integers(len(elite))] if rng.random() < 0.3 else elite[0]
            X = perturb(P0, D0, rng)
            try:
                P, D = slsqp(X)
            except Exception:
                continue
            if not np.isfinite(D):
                continue
            if D <= best * 1.02:
                fp = fingerprint(P)
                if fp not in found:
                    found[fp] = (D, P)
                    elite.append((D, P)); elite.sort(key=lambda x: x[0]); elite = elite[:5]
            best = min(best, D)
        keep = sorted([v for v in found.values() if v[0] <= best * 1.02], key=lambda x: x[0])
        for D, P in keep[:60]:
            fo.write(json.dumps({"n": n, "D": D, "pts": P.tolist()}) + "\n")
        fo.flush()
        print(f"n={n} best D={best:.6f} D^2={best*best:.5f} distinct_near={len(keep)} time={time.time()-t:.0f}s", flush=True)

if __name__ == "__main__":
    main()
