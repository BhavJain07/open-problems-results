"""Build the closed-instance table (markdown rows) and closed.tsv from runs/cert.jsonl + witnesses/."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
rows = {tuple(map(int, l.split()[:4])): l.split() for l in list(open(os.path.join(ROOT, "open_instances_2009.tsv")))[1:]}


def check(L, W, l, w, rects):
    g = bytearray(L * W)
    for (x, y, dx, dy) in rects:
        assert (dx, dy) in ((l, w), (w, l)) and 0 <= x and x + dx <= L and 0 <= y and y + dy <= W
        for i in range(x, x + dx):
            for j in range(y, y + dy):
                assert not g[i * W + j]
                g[i * W + j] = 1
    return len(rects)


out, tsv = [], ["L\tW\tl\tw\toptimum\told_UB\twaste_at_opt\tcplex_2009_status\tproof\twitness_boxes\tcert_s"]
nw = 0
for line in open(os.path.join(ROOT, "runs", "cert.jsonl")):
    r = json.loads(line)
    if not r["certified"]:
        continue
    L, W, l, w, LB = r["L"], r["W"], r["l"], r["w"], r["LB"]
    row = rows[(L, W, l, w)]
    assert int(row[4]) == LB and int(row[5]) == LB + 1
    f = os.path.join(ROOT, "witnesses", f"{L}_{W}_{l}_{w}.txt")
    wb = ""
    if os.path.exists(f):
        rects = [tuple(map(int, s.split())) for s in open(f) if not s.startswith("#")]
        wb = check(L, W, l, w, rects)
        assert wb >= LB
        nw += 1
    tsv.append(f"{L}\t{W}\t{l}\t{w}\t{LB}\t{LB+1}\t{L*W-LB*l*w}\t{row[6]}\tcertified_UNSAT({LB+1})\t{wb}\t{r['cert_s']}")
    out.append(f"| {L} | {W} | {l} | {w} | {LB} | {LB+1} | {L*W-LB*l*w} | {row[6]} | {wb if wb != '' else 'pending'} | {r['cert_s']} |")
open(os.path.join(ROOT, "closed.tsv"), "w").write("\n".join(tsv) + "\n")
open(os.path.join(ROOT, "runs", "closed_table.md"), "w").write("\n".join(out) + "\n")
print(len(out), "certified;", nw, "with verified witness")
