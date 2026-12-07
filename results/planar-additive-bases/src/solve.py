#!/usr/bin/env python3
import subprocess, time, os, json
from pab import parse_model, verify
CAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../five-sages/tools/cadical")
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

def solve(cnf, X, T, name, tlim, keep=False):
    path = "%s/cnf/%s.cnf" % (W, name)
    cnf.write(path, cnf.write_comments)
    t0 = time.time()
    p = subprocess.run(["nice", CAD, "-q", "-t", str(tlim), path], capture_output=True, text=True)
    dt = time.time() - t0
    out = "%s/logs/%s.out" % (W, name)
    open(out, "w").write(p.stdout)
    st, vals = parse_model(out)
    A = None
    if st == "SATISFIABLE":
        A = sorted(p for p in X if X[p] in vals)
        assert verify(A, T)
    if not keep:
        os.remove(path)
    return st, dt, A
