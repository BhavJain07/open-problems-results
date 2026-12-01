# Branch-and-bound proof generator for: for all w (<= m weights), p in (0,1/3]: P_p[w.v >= p] >= p.
# Floating LPs (HiGHS) only *guide*; every leaf gets an exact rational certificate checked here
# with common.py and re-checked independently by check_cert.py.
import sys, json, numpy as np
from fractions import Fraction as Fr
from scipy.optimize import linprog
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *

m = int(sys.argv[1]); out = sys.argv[2]
N = 1 << m
subs = list(range(1, N))
up = {s: [t for t in subs if dominates(t, s, m)] for s in subs}
down = {s: [t for t in subs if dominates(s, t, m)] for s in subs}
order = sorted(subs, key=lambda s: (bin(s).count('1'), sum(elems(s, m))))
order = [s for s in order if s != 1]
BASE = base_constraints(m)
Aeq = np.zeros((1, m + 1)); Aeq[0, :m] = 1

def lp(C, target):
    A = np.array([[-float(x) for x in c] for c, d in C]); b = np.array([float(d) for c, d in C])
    r = linprog(np.array(target, float), A_ub=A, b_ub=b, A_eq=Aeq, b_eq=[1], bounds=[(None, None)] * (m + 1), method='highs')
    return r

def exact_bound(C, r, target):
    """lower bound for target.x from LP duals, best over several rationalisations."""
    y0 = [-v for v in r.ineqlin.marginals]; l0 = r.eqlin.marginals[0]
    best = None; bestc = None
    for D in (1, 2, 6, 12, 60, 360, 2520, 10**4, 10**6, 10**9):
        y = [max(Fr(v).limit_denominator(D), Fr(0)) for v in y0]; lam = Fr(l0).limit_denominator(D)
        bd = check_bound(C, m, y, lam, target, 1)
        if best is None or bd > best: best, bestc = bd, (y, lam)
        if bd >= Fr(r.fun).limit_denominator(10**6) and D >= 12: break
    return best, bestc

def farkas(C):
    # max t s.t. c.x + d - t >= 0 for non-box constraints; box unrelaxed
    nb = len(C) - 2 * (m + 1)
    A = []; b = []
    for j, (c, d) in enumerate(C):
        row = [-float(x) for x in c] + ([1.0] if j < nb or j >= len(BASE) else [0.0])
        A.append(row); b.append(float(d))
    Ae = np.zeros((1, m + 2)); Ae[0, :m] = 1
    tgt = np.zeros(m + 2); tgt[m + 1] = -1
    r = linprog(tgt, A_ub=np.array(A), b_ub=np.array(b), A_eq=Ae, b_eq=[1], bounds=[(None, None)] * (m + 1) + [(-1, 1)], method='highs')
    y0 = [-v for v in r.ineqlin.marginals]; l0 = r.eqlin.marginals[0]
    for D in (1, 2, 6, 12, 60, 360, 2520, 10**4, 10**6, 10**9):
        y = [max(Fr(v).limit_denominator(D), Fr(0)) for v in y0]; lam = Fr(l0).limit_denominator(D)
        bd = check_bound(C, m, y, lam, [0] * (m + 1), 1)
        if bd > 0: return (y, lam)
    return None

def enc(y, lam):
    return {"y": {str(j): str(v) for j, v in enumerate(y) if v}, "lam": str(lam)}

nodes = []
stats = {"branch": 0, "inf": 0, "third": 0, "poly": 0}
sys.setrecursionlimit(10000)
def dfs(state, C, ins):
    tp = [0] * (m + 1); tp[m] = 1
    r1 = lp(C, tp)
    if r1.status == 2:
        cert = farkas(C)
        if cert is not None:
            nodes.append({"t": "inf", **enc(*cert)}); stats["inf"] += 1; return
    if r1.status == 0:
        a, ca = exact_bound(C, r1, tp)
        if a >= Fr(1, 3):
            nodes.append({"t": "third", **enc(*ca)}); stats["third"] += 1; return
        r2 = lp(C, [-x for x in tp])
        bneg, cb = exact_bound(C, r2, [-x for x in tp]); b = -bneg
        I = upclosure(ins, m) if ins else []
        g = gap_poly(I, m)
        lo = max(a, Fr(0)); hi = min(b, Fr(1, 3))
        if lo <= hi and nonneg_on(g, lo, hi):
            nodes.append({"t": "poly", "lo": enc(*ca), "hi": enc(*cb)}); stats["poly"] += 1; return
    und = [s for s in order if state[s] == 0]
    if not und:
        raise SystemExit(f"FAILED leaf: ins={ins} C={len(C)} status={r1.status}")
    s = und[0]
    nodes.append({"t": "branch", "s": s}); stats["branch"] += 1
    st = dict(state)
    for t in up[s]: st[t] = 1
    dfs(st, C + [set_constraint(s, m, True)], ins + [s])
    st = dict(state)
    for t in down[s]:
        if st[t] == 0: st[t] = -1
    dfs(st, C + [set_constraint(s, m, False)], ins)

state = {s: 0 for s in subs}
for t in down[1]: state[t] = -1
dfs(state, list(BASE), [])
json.dump({"m": m, "nodes": nodes}, open(out, "w"))
print(m, stats, "total", len(nodes))
