"""CP-SAT fallback for witness packings still missing. usage: python witness_cpsat.py [time_limit_s]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
from solve_one import solve
T = float(sys.argv[1]) if len(sys.argv) > 1 else 600
for line in open(os.path.join(ROOT, "runs", "cert.jsonl")):
    r = json.loads(line)
    L, W, l, w, LB = r["L"], r["W"], r["l"], r["w"], r["LB"]
    f = os.path.join(ROOT, "witnesses", f"{L}_{W}_{l}_{w}.txt")
    if not r["certified"] or os.path.exists(f):
        continue
    res = solve(L, W, l, w, LB, T, 2)
    print(L, W, l, w, LB, res["status"], res["time"], flush=True)
    if res.get("packing"):
        rects = res["packing"]
        with open(f, "w") as fw:
            fw.write(f"# {len(rects)} boxes {l}x{w} in {L}x{W}; lines: x y dx dy (lower-left corner, extents)\n")
            fw.writelines(f"{a} {b} {c} {d}\n" for (a, b, c, d) in rects)
