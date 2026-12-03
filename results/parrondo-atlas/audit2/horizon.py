"""Finite-horizon open-loop optimum (Dinis-style), arbitrary non-periodic sequences:
V_T(pi) = max over all 2^T sequences of pi.u_seq, u_{s w} = r_s + P_s u_w.
max over pi of V_T is max_i,u u_i.  Exact componentwise-dominance pruning (lossless)."""
import numpy as np, sys
from brute import mats, drift
for es in [0.0, 0.005, 0.09, 0.0936, 0.097]:
    G = mats(es)
    PA, rA = np.array(G[0][0], float), np.array(G[0][1], float)
    PB, rB = np.array(G[1][0], float), np.array(G[1][1], float)
    g = max(drift((0,1,0,1,1), G), drift((0,1,0,1,0,1,1), G))
    U = np.zeros((1, 3)); out = []
    for T in range(1, 61):
        U = np.vstack([rA + U @ PA.T, rB + U @ PB.T])
        # lossless prune: drop exact duplicates and vectors componentwise dominated (cheap pass)
        U = np.unique(np.round(U, 13), axis=0)
        keep = np.ones(len(U), bool)
        order = np.argsort(-U.sum(1)); U = U[order]
        for i in range(len(U)):
            if keep[i]:
                dom = np.all(U[i] >= U - 1e-13, axis=1); dom[:i+1] = False
                keep &= ~dom
        U = U[keep]
        if T in (5, 10, 20, 30, 40, 50, 60):
            out.append((T, len(U), U.max() - T * g, U.min(axis=0).max() - T*g))
        if len(U) > 20000: break
    print(f"eps={es}: g*={g:.10f}; (T, |U|, max_pi V_T - T g*):", [(t, n, round(a, 6)) for t, n, a, _ in out])
