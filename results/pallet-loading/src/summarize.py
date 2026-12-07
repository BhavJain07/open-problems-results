"""Merge run files into status.tsv for the 683 open instances (UB proof = LB+1 UNSAT)."""
import json, glob, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
best = {}
for f in sorted(glob.glob(os.path.join(ROOT, "runs", "open_ub_*.jsonl"))):
    for line in open(f):
        r = json.loads(line)
        k = (r["L"], r["W"], r["l"], r["w"])
        prev = best.get(k)
        if r["status"] in ("SAT", "UNSAT"):
            best[k] = r
        elif prev is None or (prev["status"] == "UNKNOWN" and r.get("nodes", 0) > prev.get("nodes", 0)):
            best[k] = r
rows = [l.split() for l in open(os.path.join(ROOT, "open_instances_2009.tsv"))][1:]
cnt = collections.Counter()
with open(os.path.join(ROOT, "status.tsv"), "w") as f:
    f.write("L\tW\tl\tw\tLB_RPA\tUB_2009\twaste_at_UB\tstatus_2009\tour_result\toptimum\tnodes\tcpu_s\n")
    for r in rows:
        L, W, l, w, LB, UB = map(int, r[:6])
        k = (L, W, l, w)
        res = best.get(k)
        if r[6].startswith("solved"):
            our, opt = "closed_by_lobato_cplex", str(LB)
        elif res is None:
            our, opt = "not_run", ""
        elif res["status"] == "UNSAT":
            our, opt = "UNSAT(LB+1)", str(LB)
        elif res["status"] == "SAT":
            our, opt = "SAT(LB+1)!!", ">=" + str(LB + 1)
        else:
            our, opt = "unknown", ""
        cnt[our] += 1
        f.write(f"{L}\t{W}\t{l}\t{w}\t{LB}\t{UB}\t{L*W-UB*l*w}\t{r[6]}\t{our}\t{opt}\t"
                f"{res.get('nodes','') if res else ''}\t{res.get('cpu','') if res else ''}\n")
print(dict(cnt))
