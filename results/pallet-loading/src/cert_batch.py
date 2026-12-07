"""For every instance refuted at N = LB+1 in the open_ub_*.jsonl runs:
  1. certify the UNSAT with tilebb_cert | checkproof (streamed, nothing stored on disk);
  2. find an explicit packing of LB boxes (witness) and verify it with an independent checker.
Appends one JSON line per instance to runs/cert.jsonl and writes witnesses/L_W_l_w.txt.
usage: cert_batch.py [node_limit]
"""
import json, glob, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "runs", "cert.jsonl")
WIT = os.path.join(ROOT, "witnesses")
os.makedirs(WIT, exist_ok=True)
NL = sys.argv[1] if len(sys.argv) > 1 else "30000000"


def check_packing(L, W, l, w, rects):
    grid = bytearray(L * W)
    for (x, y, dx, dy) in rects:
        assert (dx, dy) in ((l, w), (w, l)), "bad box"
        assert 0 <= x and x + dx <= L and 0 <= y and y + dy <= W, "out of pallet"
        for i in range(x, x + dx):
            for j in range(y, y + dy):
                assert not grid[i * W + j], "overlap"
                grid[i * W + j] = 1
    return len(rects)


def witness(L, W, l, w, n):
    for extra in ([], ["-t"]):
        p = subprocess.run(["nice", "-n", "10", os.path.join(ROOT, "bin", "tilebb"), *map(str, (L, W, l, w, n)), "22", "20000000", *extra],
                           capture_output=True, text=True)
        lines = p.stdout.split("\n")
        if not lines[0].startswith("SAT"):
            continue
        k = int(lines[1].split()[1])
        rects = [tuple(map(int, s.split())) for s in lines[2:2 + k]]
        if extra:  # transposed run packs a W x L pallet: swap coordinates back
            rects = [(y, x, dy, dx) for (x, y, dx, dy) in rects]
        assert check_packing(L, W, l, w, rects) == k >= n
        return rects
    return None


done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        r = json.loads(line)
        done.add((r["L"], r["W"], r["l"], r["w"]))
targets = {}
for f in glob.glob(os.path.join(ROOT, "runs", "open_ub_*.jsonl")):
    for line in open(f):
        r = json.loads(line)
        if r["status"] == "UNSAT":
            targets[(r["L"], r["W"], r["l"], r["w"])] = r["N"]
lb = {}
for row in list(open(os.path.join(ROOT, "open_instances_2009.tsv")))[1:]:
    c = row.split()
    lb[tuple(map(int, c[:4]))] = int(c[4])
for k in sorted(targets, key=lambda k: k):
    if k in done:
        continue
    L, W, l, w = k
    N = targets[k]
    assert N == lb[k] + 1
    t0 = time.time()
    p = subprocess.run([os.path.join(HERE, "certify.sh"), *map(str, (L, W, l, w, N, NL))], capture_output=True, text=True)
    out = p.stdout + p.stderr
    cert = next((s for s in out.split("\n") if s.startswith("CERTIFIED") or s.startswith("INVALID")), "none")
    tc = round(time.time() - t0, 1)
    t0 = time.time()
    rects = witness(L, W, l, w, N - 1)
    tw = round(time.time() - t0, 1)
    if rects:
        with open(os.path.join(WIT, f"{L}_{W}_{l}_{w}.txt"), "w") as fw:
            fw.write(f"# {len(rects)} boxes {l}x{w} in {L}x{W}; lines: x y dx dy (lower-left corner, extents)\n")
            fw.writelines(f"{a} {b} {c} {d}\n" for (a, b, c, d) in rects)
    res = dict(L=L, W=W, l=l, w=w, LB=N - 1, certified=cert.startswith("CERTIFIED"), cert=cert,
               cert_s=tc, witness=len(rects) if rects else None, witness_s=tw)
    with open(OUT, "a") as f:
        f.write(json.dumps(res) + "\n")
    print(L, W, l, w, N, cert[:40], tc, res["witness"], tw, flush=True)
