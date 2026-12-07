"""Exact confirmation of A- and D-optimal designs from a float dump (lap dump), plus Q5.2 check.
Every design whose float A-value is within 1e-6 of the minimum (or whose tau is within 0.5 of the max)
is recomputed exactly; floating error of the screen is < 1e-12, so this is rigorous."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from exact import parse, analyse
rows = []
for l in open(sys.argv[1]):
    a, t, g = l.split(' ', 2)
    rows.append((float(a), float(t), g.strip()))
label = sys.argv[2]
mA = min(r[0] for r in rows); mD = max(r[1] for r in rows)
candA = [r for r in rows if r[0] < mA + 1e-6]; candD = [r for r in rows if r[1] > mD - 0.5]
nextA = min(r[0] for r in rows if r[0] >= mA + 1e-6)
nextD = max(r[1] for r in rows if r[1] <= mD - 0.5)
def q52(g):
    A = parse(g); a = analyse(A); n = a['n']; R = a['R']
    lv = {}
    for i in range(n):
        for j in range(i + 1, n):
            lv.setdefault(A[i][j], []).append((R[i][j], i, j))
    worst = None
    for l1 in lv:
        for l2 in lv:
            if l2 > l1:
                hi = max(lv[l2]); lo = min(lv[l1])
                if hi[0] >= lo[0] and (worst is None or hi[0] - lo[0] > worst[0]):
                    worst = (hi[0] - lo[0], l2, hi, l1, lo)
    return a, worst
for crit, cand, nxt in (("A", candA, nextA), ("D", candD, nextD)):
    ex = [(analyse(parse(g)), g) for _, _, g in cand]
    key = (lambda a: a['sumR']) if crit == "A" else (lambda a: -a['tau'])
    best = min(key(a) for a, _ in ex)
    opt = [g for a, g in ex if key(a) == best]
    a, w = q52(opt[0])
    val = a['sumR'] if crit == "A" else a['tau']
    gap = (nxt - mA) if crit == "A" else (mD - nxt)
    print(f"{label} {crit}-optimal: unique={len(opt)==1} value={val} next-best float gap={gap:.6g} graph: {opt[0]}")
    if w:
        d, l2, hi, l1, lo = w
        kind = "STRICT" if d > 0 else "TIE"
        print(f"   Q5.2 {kind}: pair {hi[1:]} concurrence {l2} has R={hi[0]}, pair {lo[1:]} concurrence {l1} has R={lo[0]}")
    else:
        print("   Q5.2 holds")
