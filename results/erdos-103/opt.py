"""Multistart / basin-hopping search for n points in R^2 with min distance >= 1
minimising the diameter.  Formulation: min t s.t. 1 <= |xi-xj|^2 <= t.

Usage: python opt.py N_START N_END STARTS SEED OUTFILE
Writes JSON lines: {"n":..,"D":..,"pts":[[x,y],..]} for every polished local optimum
with D within 2% of the best seen for that n (deduplicated by distance fingerprint).
"""
import sys, json, time
import numpy as np
from scipy.optimize import minimize

def pairs(n):
    I, J = np.triu_indices(n, 1)
    return I, J

def penalty_relax(X, R, iters=300):
    """Push points apart (d>=1) inside disc of radius R using L-BFGS on a penalty."""
    n = len(X)
    I, J = pairs(n)
    def f(z):
        P = z.reshape(n, 2)
        d = P[I] - P[J]
        d2 = (d * d).sum(1)
        v = np.maximum(0, 1.0 - d2)
        r2 = (P * P).sum(1)
        w = np.maximum(0, r2 - R * R)
        val = (v * v).sum() + (w * w).sum()
        g = np.zeros_like(P)
        coef = (-4 * v)[:, None] * d
        np.add.at(g, I, coef)
        np.add.at(g, J, -coef)
        g += (4 * w)[:, None] * P
        return val, g.ravel()
    res = minimize(f, X.ravel(), jac=True, method="L-BFGS-B", options={"maxiter": iters})
    return res.x.reshape(n, 2)

def slsqp(X, maxiter=400):
    n = len(X)
    I, J = pairs(n)
    m = len(I)
    d = X[I] - X[J]
    t0 = (d * d).sum(1).max()
    z0 = np.concatenate([X.ravel(), [t0]])
    def obj(z):
        return z[-1]
    def gobj(z):
        g = np.zeros_like(z); g[-1] = 1; return g
    def cons(z):
        P = z[:-1].reshape(n, 2)
        d = P[I] - P[J]
        d2 = (d * d).sum(1)
        return np.concatenate([d2 - 1.0, z[-1] - d2])
    def jcons(z):
        P = z[:-1].reshape(n, 2)
        d = P[I] - P[J]
        Jm = np.zeros((2 * m, 2 * n + 1))
        rows = np.arange(m)
        Jm[rows, 2 * I] = 2 * d[:, 0]; Jm[rows, 2 * I + 1] = 2 * d[:, 1]
        Jm[rows, 2 * J] = -2 * d[:, 0]; Jm[rows, 2 * J + 1] = -2 * d[:, 1]
        Jm[m + rows] = -Jm[rows]
        Jm[m + rows, -1] = 1
        return Jm
    res = minimize(obj, z0, jac=gobj, method="SLSQP",
                   constraints=[{"type": "ineq", "fun": cons, "jac": jcons}],
                   options={"maxiter": maxiter, "ftol": 1e-13})
    P = res.x[:-1].reshape(n, 2)
    d = P[I] - P[J]
    d2 = (d * d).sum(1)
    mn = np.sqrt(d2.min()); mx = np.sqrt(d2.max())
    return P / mn, mx / mn  # rescale so min distance exactly 1

def fingerprint(P):
    n = len(P)
    I, J = pairs(n)
    d = np.sqrt(((P[I] - P[J]) ** 2).sum(1))
    return tuple(np.round(np.sort(d), 4))

def main():
    n0, n1, starts, seed, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    rng = np.random.default_rng(seed)
    fo = open(out, "a")
    for n in range(n0, n1 + 1):
        t = time.time()
        best = np.inf
        found = {}
        bestP = None
        for s in range(starts):
            # disc radius from hexagonal density, with jitter
            R = 0.5 * np.sqrt(n * np.sqrt(3) / 2 / np.pi) * 2 * rng.uniform(0.95, 1.12)
            if bestP is not None and s % 3 == 2:
                # basin hop: perturb current best
                X = bestP + rng.normal(0, rng.uniform(0.05, 0.4), bestP.shape)
                k = rng.integers(1, 4)
                idx = rng.choice(n, k, replace=False)
                ang = rng.uniform(0, 2 * np.pi, k); rad = R * np.sqrt(rng.uniform(0, 1, k))
                X[idx] = np.c_[rad * np.cos(ang), rad * np.sin(ang)]
            else:
                ang = rng.uniform(0, 2 * np.pi, n); rad = R * np.sqrt(rng.uniform(0, 1, n))
                X = np.c_[rad * np.cos(ang), rad * np.sin(ang)]
            X = penalty_relax(X, R)
            try:
                P, D = slsqp(X)
            except Exception:
                continue
            if not np.isfinite(D):
                continue
            if D < best - 1e-9:
                best = D; bestP = P
            if D <= best * 1.02:
                fp = fingerprint(P)
                if fp not in found:
                    found[fp] = (D, P)
        keep = [(D, P) for D, P in found.values() if D <= best * 1.02]
        keep.sort(key=lambda x: x[0])
        for D, P in keep[:60]:
            fo.write(json.dumps({"n": n, "D": D, "pts": P.tolist()}) + "\n")
        fo.flush()
        print(f"n={n} best D={best:.6f} D^2={best*best:.5f} distinct_near={len(keep)} time={time.time()-t:.0f}s", flush=True)

if __name__ == "__main__":
    main()
