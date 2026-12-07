#!/usr/bin/env python3
"""Independent check of every witness file (no SAT code used).
Rectangle witness rSX_SY_kK.json: list of [x,y]; checks A subset Z>=0^2, |A|=K, A+A >= [0,SX]x[0,SY].
Hex witnesses hexR_m_kK.json / hexA_n_kK.json / hexG_n_M_kK.json as documented in hexsat.py."""
import json, glob, os, re, sys
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def sums(A): return {(a[0]+b[0], a[1]+b[1]) for a in A for b in A}
def hn(p): return max(abs(p[0]), abs(p[1]), abs(p[0]+p[1]))
bad = 0; n = 0
for f in sorted(glob.glob(W + "/witnesses/*.json")):
    b = os.path.basename(f); A = [tuple(p) for p in json.load(open(f))]; S = sums(A); n += 1
    m = re.match(r"r(\d+)_(\d+)_k(\d+)\.json", b)
    if m:
        sx, sy, k = map(int, m.groups())
        ok = len(set(A)) == k and all(p[0] >= 0 and p[1] >= 0 for p in A) and \
             all((x, y) in S for x in range(sx+1) for y in range(sy+1))
    elif b.startswith("hexR_"):
        mm, k = map(int, re.findall(r"\d+", b))
        T = [(x, y) for x in range(-2*mm, 2*mm+1) for y in range(-2*mm, 2*mm+1) if hn((x, y)) <= 2*mm]
        ok = len(set(A)) == k and all(hn(p) <= mm for p in A) and all(t in S for t in T)
    elif b.startswith("hexA_"):
        nn, k = map(int, re.findall(r"\d+", b))
        T = [(u, v) for u in range(2*nn+1) for v in range(2*nn+1) if abs(u-v) <= nn]
        ok = len(set(A)) == k and all(p[0] >= 0 and p[1] >= 0 for p in A) and all(t in S for t in T)
    elif b.startswith("hexG_"):
        nn, M, k = map(int, re.findall(r"\d+", b))
        T = [(x, y) for x in range(-nn, nn+1) for y in range(-nn, nn+1) if hn((x, y)) <= nn]
        ok = len(set(A)) == k and all(t in S for t in T)
    elif b.startswith("sq_"):
        s, k = map(int, re.findall(r"\d+", b))
        ok = len(set(A)) == k and all(p[0] >= 0 and p[1] >= 0 for p in A) and \
             all((x, y) in S for x in range(s+1) for y in range(s+1))
    else:
        continue
    if not ok:
        bad += 1; print("FAIL", b)
print("checked", n, "witnesses, failures:", bad)
