"""Exact gamma_r(G x H) via HiGHS MIP for listed pairs.
usage: ilp_pairs.py r fileA fileB pairs.txt out.txt [time_limit]
For each pair prints: i j K=gamma(G)gamma(H)-1 opt dual_bound status verdict
verdict OK  <=> dual bound > K (so gamma_r(GxH) >= K+1 = gamma(G)gamma(H))."""
import sys, highspy, numpy as np
from collections import deque

def load(f):
    out = []
    for line in open(f):
        t = line.split()
        n, gm, rho = int(t[0]), int(t[1]), int(t[2])
        adj = [int(x, 16) for x in t[3:3 + n]]
        out.append((n, gm, rho, adj))
    return out

def dist(n, adj):
    D = [[-1] * n for _ in range(n)]
    for s in range(n):
        D[s][s] = 0; q = deque([s])
        while q:
            u = q.popleft()
            for v in range(n):
                if adj[u] >> v & 1 and D[s][v] < 0:
                    D[s][v] = D[s][u] + 1; q.append(v)
    return D

def solve(r, G, H, tl):
    m, n = G[0], H[0]; DG, DH = dist(m, G[3]), dist(n, H[3]); V = m * n
    h = highspy.Highs(); h.setOptionValue("output_flag", False)
    h.setOptionValue("mip_rel_gap", 0.0); h.setOptionValue("mip_abs_gap", 0.0)
    h.setOptionValue("time_limit", float(tl)); h.setOptionValue("threads", 1)
    for c in range(V):
        h.addVar(0.0, 1.0); h.changeColCost(c, 1.0); h.changeColIntegrality(c, highspy.HighsVarType.kInteger)
    for p in range(V):
        a, b = divmod(p, n)
        idx = [c for c in range(V) if DG[c // n][a] + DH[c % n][b] <= r]
        h.addRow(1.0, highspy.kHighsInf, len(idx), np.array(idx, dtype=np.int32), np.ones(len(idx)))
    h.run()
    info = h.getInfo()
    return info.objective_function_value, info.mip_dual_bound, str(h.getModelStatus())

if __name__ == "__main__":
    r = int(sys.argv[1]); A = load(sys.argv[2]); B = load(sys.argv[3])
    pairs = [tuple(map(int, l.split()[:2])) for l in open(sys.argv[4]) if l.strip()]
    tl = float(sys.argv[6]) if len(sys.argv) > 6 else 3600
    with open(sys.argv[5], "w") as out:
        for i, j in pairs:
            K = A[i][1] * B[j][1] - 1
            opt, db, st = solve(r, A[i], B[j], tl)
            verdict = "OK" if db > K + 1e-6 else ("VIOLATION" if opt <= K + 1e-6 else "UNDECIDED")
            out.write(f"{i} {j} K={K} opt={opt:g} dual={db:g} status={st} {verdict}\n"); out.flush()
