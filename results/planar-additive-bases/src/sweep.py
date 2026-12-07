#!/usr/bin/env python3
"""Find k(sx,sy) by SAT. Starts at lower bound lb, increases k until SAT.
Writes witness and logs. Usage: sweep.py sx sy lb timeout_sec [ub]"""
import sys, subprocess, time, json, os
from rectsat import build
from pab import parse_model, verify, rect
CAD = os.path.join(os.path.dirname(__file__), "../../five-sages/tools/cadical")
W = os.path.join(os.path.dirname(__file__), "..")

def run(sx, sy, k, tlim):
    path = "%s/cnf/r%d_%d_%d.cnf" % (W, sx, sy, k)
    cnf = build(sx, sy, k)
    cnf.write(path, cnf.write_comments)
    t0 = time.time()
    p = subprocess.run(["nice", CAD, "-q", "-t", str(tlim), path], capture_output=True, text=True)
    dt = time.time() - t0
    out = "%s/logs/r%d_%d_%d.out" % (W, sx, sy, k)
    open(out, "w").write(p.stdout)
    st, vals = parse_model(out)
    A = None
    if st == "SATISFIABLE":
        X = {}
        for line in open(path):
            if line.startswith("c xvar"):
                _, _, v, x, y = line.split(); X[int(v)] = (int(x), int(y))
            elif line.startswith("p"):
                break
        A = sorted(X[v] for v in X if v in vals)
        assert verify(A, rect(sx, sy)) and len(A) <= k
        json.dump(A, open("%s/witnesses/r%d_%d_k%d.json" % (W, sx, sy, len(A)), "w"))
    os.remove(path)
    return st, dt, A

if __name__ == "__main__":
    sx, sy, lb, tl = map(int, sys.argv[1:5])
    k = lb
    while True:
        st, dt, A = run(sx, sy, k, tl)
        rec = dict(sx=sx, sy=sy, k=k, status=st, sec=round(dt, 2))
        print(json.dumps(rec), flush=True)
        with open(W + "/logs/sweep.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")
        if st == "SATISFIABLE":
            break
        if st != "UNSATISFIABLE":
            break
        k += 1
