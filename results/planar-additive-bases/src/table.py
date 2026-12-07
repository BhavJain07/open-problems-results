#!/usr/bin/env python3
"""Summarise rectangle results: value, and the UNSAT instance needed for its lower bound."""
import json, os
from solve import W
from known_kkr import KNOWN
SAT, UNSAT = {}, {}
for l in open(W + "/logs/sweep.jsonl"):
    r = json.loads(l); key = (r["sx"], r["sy"])
    if r["status"] == "SATISFIABLE": SAT[key] = min(SAT.get(key, 99), r["k"])
    elif r["status"] == "UNSATISFIABLE": UNSAT[key] = max(UNSAT.get(key, 0), r["k"])
def val(a, b):
    a, b = max(a, b), min(a, b)
    return SAT.get((a, b), KNOWN.get((a, b)))
rows = []
for (sx, sy), k in sorted(SAT.items(), key=lambda t: (t[0][1], t[0][0])):
    if UNSAT.get((sx, sy)) == k - 1: lb = "UNSAT(k-1)"
    else:
        nb = [v for v in (val(sx - 1, sy), val(sx, sy - 1)) if v]
        lb = "mono" if nb and max(nb) == k else "??"
    rows.append((sx, sy, k, lb, KNOWN.get((sx, sy))))
if __name__ == "__main__":
    import sys
    for r in rows: print(*r)
