#!/usr/bin/env python3
"""Usage: hexsweep.py R m k0 tl | A n k0 tl | G n M k0 tl  -- increase k until SAT."""
import sys, json
from hexsat import build_R, build_A, build_G, H, TA
from solve import solve, W
var = sys.argv[1]
if var == "G":
    n, M, k, tl = map(int, sys.argv[2:6]); T = H(n); par = (n, M)
else:
    n, k, tl = map(int, sys.argv[2:5]); T = H(2 * n) if var == "R" else TA(n); par = (n,)
while True:
    cnf, X = {"R": build_R, "A": build_A, "G": build_G}[var](*par, k)
    name = "hex%s_%s_k%d" % (var, "_".join(map(str, par)), k)
    st, dt, A = solve(cnf, X, T, name, tl)
    rec = dict(var=var, par=par, k=k, status=st, sec=round(dt, 2), nv=cnf.nv, ncl=len(cnf.clauses))
    print(json.dumps(rec), flush=True)
    open(W + "/logs/hexsweep.jsonl", "a").write(json.dumps(rec) + "\n")
    if A is not None:
        json.dump(A, open("%s/witnesses/%s.json" % (W, name), "w"))
    if st != "UNSATISFIABLE": break
    k += 1
