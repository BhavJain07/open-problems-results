# Parallel version of gen_cert.py (same certificate format, same checker).
# usage: gen_cert_par.py m out.json [split_depth] [workers] [order]
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import sys, json, time, numpy as np
from fractions import Fraction as Fr
from multiprocessing import Pool
from scipy.optimize import linprog
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

m = int(sys.argv[1]); out = sys.argv[2]
DEPTH = int(sys.argv[3]) if len(sys.argv) > 3 else 10
WORKERS = int(sys.argv[4]) if len(sys.argv) > 4 else 3
ORD = sys.argv[5] if len(sys.argv) > 5 else 'A'
N = 1 << m
subs = list(range(1, N))
up = {s: [t for t in subs if dominates(t, s, m)] for s in subs}
down = {s: [t for t in subs if dominates(s, t, m)] for s in subs}
if ORD == 'A': order = sorted(subs, key=lambda s: (bin(s).count('1'), sum(elems(s, m))))
elif ORD == 'C': order = sorted(subs, key=lambda s: (bin(s).count('1'), -sum(elems(s, m))))
elif ORD == 'D': order = sorted(subs, key=lambda s: -sum(0.8 ** i for i in elems(s, m)))
elif ORD == 'E': order = sorted(subs, key=lambda s: sum(0.8 ** i for i in elems(s, m)))
order = [s for s in order if s != 1]
BASE = base_constraints(m)
Aeq = np.zeros((1, m + 1)); Aeq[0, :m] = 1
SIZE = [bin(s).count('1') for s in range(N)]
PBASIS = []
for k in range(m + 1):
    t = [Fr(1)]
    for _ in range(k): t = pmul(t, [Fr(0), Fr(1)])
    for _ in range(m - k): t = pmul(t, [Fr(1), Fr(-1)])
    PBASIS.append(t)

def lp(C, target):
    A = np.array([[-float(x) for x in c] for c, d in C]); b = np.array([float(d) for c, d in C])
    return linprog(np.array(target, float), A_ub=A, b_ub=b, A_eq=Aeq, b_eq=[1], bounds=[(None, None)] * (m + 1), method='highs')

DENS = (1, 2, 6, 12, 60, 360, 2520, 10**4, 10**6, 10**9)
def exact_bound(C, r, target):
    y0 = [-v for v in r.ineqlin.marginals]; l0 = r.eqlin.marginals[0]
    best = None; bestc = None; fv = Fr(r.fun).limit_denominator(10**6)
    for D in DENS:
        y = [max(Fr(v).limit_denominator(D), Fr(0)) if abs(v) > 1e-12 else Fr(0) for v in y0]; lam = Fr(l0).limit_denominator(D)
        bd = check_bound(C, m, y, lam, target, 1)
        if best is None or bd > best: best, bestc = bd, (y, lam)
        if bd >= fv and D >= 12: break
    return best, bestc

def farkas(C):
    nb = len(C) - 2 * (m + 1)
    A = []; b = []
    for j, (c, d) in enumerate(C):
        row = [-float(x) for x in c] + ([1.0] if j < nb or j >= len(BASE) else [0.0])
        A.append(row); b.append(float(d))
    Ae = np.zeros((1, m + 2)); Ae[0, :m] = 1
    tgt = np.zeros(m + 2); tgt[m + 1] = -1
    r = linprog(tgt, A_ub=np.array(A), b_ub=np.array(b), A_eq=Ae, b_eq=[1], bounds=[(None, None)] * (m + 1) + [(-1, 1)], method='highs')
    y0 = [-v for v in r.ineqlin.marginals]; l0 = r.eqlin.marginals[0]
    for D in DENS:
        y = [max(Fr(v).limit_denominator(D), Fr(0)) if abs(v) > 1e-12 else Fr(0) for v in y0]; lam = Fr(l0).limit_denominator(D)
        if check_bound(C, m, y, lam, [0] * (m + 1), 1) > 0: return (y, lam)
    return None

def enc(y, lam):
    return {"y": {str(j): str(v) for j, v in enumerate(y) if v}, "lam": str(lam)}

def close(state, C):
    """try to close node; returns leaf dict or None"""
    tp = [0] * (m + 1); tp[m] = 1
    r1 = lp(C, tp)
    if r1.status == 2:
        cert = farkas(C)
        if cert is not None: return {"t": "inf", **enc(*cert)}
        return None
    if r1.status != 0: return None
    a, ca = exact_bound(C, r1, tp)
    if a >= Fr(1, 3): return {"t": "third", **enc(*ca)}
    r2 = lp(C, [-x for x in tp])
    if r2.status != 0: return None
    bneg, cb = exact_bound(C, r2, [-x for x in tp]); b = -bneg
    cnt = [0] * (m + 1)
    for t in subs:
        if state[t] == 1: cnt[SIZE[t]] += 1
    g = [Fr(0)]
    for k in range(m + 1):
        if cnt[k]: g = padd(g, [cnt[k] * c for c in PBASIS[k]])
    g = padd(g, [Fr(0), Fr(-1)])
    lo = max(a, Fr(0)); hi = min(b, Fr(1, 3))
    if lo <= hi and nonneg_on(g, lo, hi): return {"t": "poly", "lo": enc(*ca), "hi": enc(*cb)}
    return None

def children(state, C, ins):
    und = [s for s in order if state[s] == 0]
    if not und: raise RuntimeError(f"FAILED leaf ins={ins}")
    s = und[0]
    st = dict(state)
    for t in up[s]: st[t] = 1
    c1 = (st, C + [set_constraint(s, m, True)], ins + [s])
    st = dict(state)
    for t in down[s]:
        if st[t] == 0: st[t] = -1
    c2 = (st, C + [set_constraint(s, m, False)], ins)
    return s, c1, c2

def solve(task):
    state, C, ins = task
    nodes = []
    stack = [(state, C, ins)]
    while stack:
        st, CC, ii = stack.pop()
        leaf = close(st, CC)
        if leaf is not None: nodes.append(leaf); continue
        s, c1, c2 = children(st, CC, ii)
        nodes.append({"t": "branch", "s": s})
        stack.append(c2); stack.append(c1)   # preorder: in-child first
    return nodes

if __name__ == "__main__":
    t0 = time.time()
    state = {s: 0 for s in subs}
    for t in down[1]: state[t] = -1
    # top part, sequential, to depth DEPTH
    top = []; tasks = []
    def rec(state, C, ins, d):
        leaf = close(state, C)
        if leaf is not None: top.append(leaf); return
        if d == DEPTH:
            top.append({"t": "task", "id": len(tasks)}); tasks.append((state, C, ins)); return
        s, c1, c2 = children(state, C, ins)
        top.append({"t": "branch", "s": s})
        rec(*c1, d + 1); rec(*c2, d + 1)
    rec(state, list(BASE), [], 0)
    print(f"m={m} tasks={len(tasks)} top={len(top)} t={time.time()-t0:.0f}s", flush=True)
    res = [None] * len(tasks)
    with Pool(WORKERS) as pool:
        for i, r in enumerate(pool.imap(solve, tasks)):
            res[i] = r
            if i % 10 == 0 or i == len(tasks) - 1:
                print(f"task {i+1}/{len(tasks)} nodes={len(r)} total={sum(len(x) for x in res if x)} t={time.time()-t0:.0f}s", flush=True)
    nodes = []
    for nd in top:
        if nd["t"] == "task": nodes.extend(res[nd["id"]])
        else: nodes.append(nd)
    st = {}
    for nd in nodes: st[nd["t"]] = st.get(nd["t"], 0) + 1
    json.dump({"m": m, "nodes": nodes}, open(out, "w"))
    print(m, st, "total", len(nodes), f"time {time.time()-t0:.0f}s", flush=True)
