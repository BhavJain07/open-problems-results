"""Retry witness packings (LB boxes) for certified instances that still lack one.
Tries tilebb4 with raster-restricted placements (-r / -R; lossy for UNSAT, fine for SAT since every
packing found is verified independently), in both scan directions.  usage: witness_retry.py [node_limit]
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
WIT = os.path.join(ROOT, "witnesses")
NL = sys.argv[1] if len(sys.argv) > 1 else "50000000"


def check_packing(L, W, l, w, rects):
    grid = bytearray(L * W)
    for (x, y, dx, dy) in rects:
        assert (dx, dy) in ((l, w), (w, l)) and 0 <= x and x + dx <= L and 0 <= y and y + dy <= W
        for i in range(x, x + dx):
            for j in range(y, y + dy):
                assert not grid[i * W + j], "overlap"
                grid[i * W + j] = 1
    return len(rects)


def attempt(L, W, l, w, n):
    for flags in (["-r"], ["-r", "-t"], ["-R"], ["-R", "-t"], ["-c", "-r"]):
        p = subprocess.run(["nice", "-n", "10", os.path.join(ROOT, "bin", "tilebb4"), *map(str, (L, W, l, w, n)), "22", NL, *flags],
                           capture_output=True, text=True)
        lines = p.stdout.split("\n")
        if not lines[0].startswith("SAT"):
            continue
        bi = next(i for i, s in enumerate(lines) if s.startswith("BOXES"))
        k = int(lines[bi].split()[1])
        rects = [tuple(map(int, s.split())) for s in lines[bi + 1:bi + 1 + k]]
        if "-t" in flags:
            rects = [(y, x, dy, dx) for (x, y, dx, dy) in rects]
        assert check_packing(L, W, l, w, rects) == k >= n
        with open(os.path.join(WIT, f"{L}_{W}_{l}_{w}.txt"), "w") as fw:
            fw.write(f"# {k} boxes {l}x{w} in {L}x{W}; lines: x y dx dy (lower-left corner, extents)\n")
            fw.writelines(f"{a} {b} {c} {d}\n" for (a, b, c, d) in rects)
        return (L, W, l, w, n, " ".join(flags))
    return (L, W, l, w, n, None)


todo = []
for line in open(os.path.join(ROOT, "runs", "cert.jsonl")):
    r = json.loads(line)
    if r["certified"] and not os.path.exists(os.path.join(WIT, f"{r['L']}_{r['W']}_{r['l']}_{r['w']}.txt")):
        todo.append((r["L"], r["W"], r["l"], r["w"], r["LB"]))
print(len(todo), "to retry", flush=True)
with ThreadPoolExecutor(2) as ex:
    for res in ex.map(lambda t: attempt(*t), todo):
        print(*res, flush=True)
