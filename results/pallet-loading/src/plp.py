"""Manufacturer's pallet loading problem: exact feasibility model on raster points.

Question answered: can N identical l x w boxes (90-degree rotation allowed) be packed
orthogonally into an L x W pallet?

Model (Beasley / Dowsland stable-set formulation restricted to raster points):
  x[o,i,j] = 1  iff a box in orientation o has its lower-left corner at (i,j),
  i in R_L, j in R_W (reduced raster points; Scheithauer-Terno normalisation).
  For every (p,q) in R_L x R_W: at most one box covers the unit cell [p,p+1) x [q,q+1).
  (Two overlapping boxes overlap in a cell whose lower-left corner is (max of x-starts,
  max of y-starts), which is a raster pair, so these cliques are sufficient.)
Extra valid cuts (Barnes-type 1-D knapsack projections):
  for every column p in R_L: sum of y-extents of boxes covering column p <= K(W),
  for every row q in R_W:    sum of x-extents of boxes covering row q    <= K(L),
  where K(D) = max{a*l + b*w <= D}.
"""
import sys


def conic(D, l, w):
    s = set()
    for a in range(D // l + 1):
        r = D - a * l
        for b in range(r // w + 1):
            s.add(a * l + b * w)
    return sorted(s)


def raster(D, l, w):
    X = conic(D, l, w)
    Xs = set(X)
    def down(z):
        while z not in Xs:
            z -= 1
        return z
    return sorted({down(D - x) for x in X})


def knap(D, l, w):
    return max(conic(D, l, w))


def positions(L, W, l, w):
    """List of boxes (x, y, dx, dy) with lower-left corners on raster points."""
    RL, RW = raster(L, l, w), raster(W, l, w)
    boxes = []
    for (dx, dy) in ((l, w), (w, l)):
        for i in RL:
            if i + dx > L:
                continue
            for j in RW:
                if j + dy > W:
                    continue
                boxes.append((i, j, dx, dy))
    return RL, RW, boxes


def build_cpsat(L, W, l, w, N, barnes=True, hint=None):
    from ortools.sat.python import cp_model
    RL, RW, boxes = positions(L, W, l, w)
    m = cp_model.CpModel()
    x = [m.NewBoolVar(f"b{k}") for k in range(len(boxes))]
    for p in RL:
        cov_col = [k for k, (i, j, dx, dy) in enumerate(boxes) if i <= p < i + dx]
        for q in RW:
            c = [k for k in cov_col if boxes[k][1] <= q < boxes[k][1] + boxes[k][3]]
            if len(c) > 1:
                m.AddAtMostOne([x[k] for k in c])
        if barnes:
            m.Add(sum(boxes[k][3] * x[k] for k in cov_col) <= knap(W, l, w))
    if barnes:
        for q in RW:
            cov = [k for k, (i, j, dx, dy) in enumerate(boxes) if j <= q < j + dy]
            m.Add(sum(boxes[k][2] * x[k] for k in cov) <= knap(L, l, w))
    m.Add(sum(x) >= N)
    return m, x, boxes


def check_packing(L, W, l, w, rects):
    """Independent checker: rects = list of (x, y, dx, dy)."""
    for (x, y, dx, dy) in rects:
        assert (dx, dy) in ((l, w), (w, l)), "bad size"
        assert 0 <= x and x + dx <= L and 0 <= y and y + dy <= W, "outside"
    n = len(rects)
    for a in range(n):
        xa, ya, ka, ha = rects[a]
        for b in range(a + 1, n):
            xb, yb, kb, hb = rects[b]
            if xa < xb + kb and xb < xa + ka and ya < yb + hb and yb < ya + ha:
                raise AssertionError(f"overlap {rects[a]} {rects[b]}")
    return n


if __name__ == "__main__":
    L, W, l, w, N = map(int, sys.argv[1:6])
    RL, RW, boxes = positions(L, W, l, w)
    print(len(RL), len(RW), len(boxes))
