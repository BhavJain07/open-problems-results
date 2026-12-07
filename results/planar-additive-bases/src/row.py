#!/usr/bin/env python3
"""Sweep a row sy for sx = a..b, using lb = max(k(sx-1,sy), k(sx,sy-1)) from results/known."""
import sys, json, os
from sweep import run, W
from known_kkr import KNOWN
def load():
    R = {}
    p = W + "/logs/sweep.jsonl"
    if os.path.exists(p):
        for l in open(p):
            r = json.loads(l)
            if r["status"] == "SATISFIABLE":
                key = (max(r["sx"], r["sy"]), min(r["sx"], r["sy"]))
                R[key] = min(R.get(key, 99), r["k"])
    return R
def kval(R, a, b):
    a, b = max(a, b), min(a, b)
    if (a, b) in KNOWN: return KNOWN[(a, b)]
    return R.get((a, b))
sy, a, b, tl = map(int, sys.argv[1:5])
for sx in range(a, b + 1):
    R = load()
    lbs = [v for v in (kval(R, sx - 1, sy), kval(R, sx, sy - 1)) if v]
    k = max(lbs) if lbs else 1
    while True:
        st, dt, A = run(sx, sy, k, tl)
        rec = dict(sx=sx, sy=sy, k=k, status=st, sec=round(dt, 2))
        print(json.dumps(rec), flush=True)
        with open(W + "/logs/sweep.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")
        if st != "UNSATISFIABLE": break
        k += 1
    if st != "SATISFIABLE": break
