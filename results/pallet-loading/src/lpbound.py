"""LP relaxation bound of the raster-point clique formulation (+ Barnes cuts) via HiGHS."""
import sys, os, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plp import positions, knap
import highspy


def build_rows(L, W, l, w, barnes=True):
    RL, RW, boxes = positions(L, W, l, w)
    rows = []  # (list of (k, coef), rhs)
    for p in RL:
        col = [k for k, (i, j, dx, dy) in enumerate(boxes) if i <= p < i + dx]
        for q in RW:
            c = [k for k in col if boxes[k][1] <= q < boxes[k][1] + boxes[k][3]]
            if len(c) > 1:
                rows.append(([(k, 1) for k in c], 1))
        if barnes:
            rows.append(([(k, boxes[k][3]) for k in col], knap(W, l, w)))
    if barnes:
        for q in RW:
            r = [k for k, (i, j, dx, dy) in enumerate(boxes) if j <= q < j + dy]
            rows.append(([(k, boxes[k][2]) for k in r], knap(L, l, w)))
    return boxes, rows


def lp_bound(L, W, l, w, barnes=True):
    boxes, rows = build_rows(L, W, l, w, barnes)
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("threads", 1)
    n = len(boxes)
    inf = highspy.kHighsInf
    for k in range(n):
        h.addVar(0.0, 1.0)
    h.changeColsCost(n, np.arange(n, dtype=np.int32), -np.ones(n))
    for terms, rhs in rows:
        idx = np.array([t[0] for t in terms], dtype=np.int32)
        val = np.array([t[1] for t in terms], dtype=float)
        h.addRow(-inf, float(rhs), len(idx), idx, val)
    h.run()
    return -h.getInfo().objective_function_value, h, boxes, rows


if __name__ == "__main__":
    L, W, l, w = map(int, sys.argv[1:5])
    t = time.time()
    v, *_ = lp_bound(L, W, l, w, barnes=True)
    v0, *_ = lp_bound(L, W, l, w, barnes=False)
    print(L, W, l, w, "LP+barnes", round(v, 4), "LP", round(v0, 4), "area", L * W // (l * w), round(time.time() - t, 1))
