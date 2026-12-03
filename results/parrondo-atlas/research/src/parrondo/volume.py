"""Certified volume of the Parrondo region by exact monotone box subdivision (finder side).

All coordinates are dyadic integers (k / 2^level) and every sign test is exact
integer arithmetic (numpy int64, with an explicit overflow bound asserted).

Key fact (proved in PAPER.md, re-checked by verify.py): with
    fB(p1,p2)      = p1 p2^(M-1) - (1-p1)(1-p2)^(M-1)
    fmix(a,p1,p2)  = fB(gamma a + (1-gamma) p1, gamma a + (1-gamma) p2)
fB is increasing in p1, p2 and fmix is increasing in a, p1, p2. So on a box,
"B loses everywhere" is decided at the top corner, "mix wins everywhere" at the
bottom corner, and vice versa for "nowhere". Boxes that are neither are split.
"""
from __future__ import annotations

import numpy as np

INT64_SAFE = 2**62


def _children(idx: np.ndarray) -> np.ndarray:
    d = idx.shape[1]
    k = np.arange(1 << d)
    bits = ((k[:, None] >> np.arange(d)[None, :]) & 1)  # (2^d, d)
    return (2 * idx[:, None, :] + bits[None, :, :]).reshape(-1, d)


def _fB_scaled(x, y, n, M):
    return x * y ** (M - 1) - (n - x) * (n - y) ** (M - 1)


def classify_ring(idx, n, M, gnum, gden):
    """idx columns (a, p1, p2). Mixture coins scaled by gden*n."""
    a0, x0, y0 = idx[:, 0], idx[:, 1], idx[:, 2]
    a1, x1, y1 = a0 + 1, x0 + 1, y0 + 1
    D = gden * n
    assert D ** M * 2 < INT64_SAFE

    def fm(a, x, y):
        q0 = gnum * a + (gden - gnum) * x
        q = gnum * a + (gden - gnum) * y
        return q0 * q ** (M - 1) - (D - q0) * (D - q) ** (M - 1)

    inside = (_fB_scaled(x1, y1, n, M) < 0) & (fm(a0, x0, y0) > 0)
    outside = (_fB_scaled(x0, y0, n, M) >= 0) | (fm(a1, x1, y1) <= 0)
    return inside, outside


def classify_ring_anygamma(idx, n, witnesses=16, pieces=8):
    """M = 3, 'there is some gamma in (0,1) for which the mixture wins'.
    inside : some gamma = k/witnesses wins at the bottom corner (monotone => whole box)
    outside: fB(bottom) >= 0 (B does not lose anywhere), or at the top corner the cubic
             g(gamma) = fmix has all Bernstein coefficients <= 0 on each of the `pieces`
             subintervals [j/pieces, (j+1)/pieces]  (=> g <= 0 on [0,1])."""
    a0, x0, y0 = idx[:, 0], idx[:, 1], idx[:, 2]
    a1, x1, y1 = a0 + 1, x0 + 1, y0 + 1
    W = witnesses
    D = W * n
    assert 2 * D ** 3 < INT64_SAFE
    win = np.zeros(len(idx), bool)
    for k in range(1, W):
        q0 = k * a0 + (W - k) * x0
        q = k * a0 + (W - k) * y0
        win |= (q0 * q * q - (D - q0) * (D - q) ** 2) > 0
    inside = (_fB_scaled(x1, y1, n, 3) < 0) & win
    S = pieces
    E = S * n
    assert 12 * E ** 3 < INT64_SAFE
    allneg = np.ones(len(idx), bool)
    for j in range(S):
        # linear forms at gamma = j/S and (j+1)/S, scaled by E = S*n
        u1 = (S - j) * x1 + j * a1
        v1 = (S - j - 1) * x1 + (j + 1) * a1
        u = (S - j) * y1 + j * a1
        v = (S - j - 1) * y1 + (j + 1) * a1
        U1, V1, Uu, Vv = E - u1, E - v1, E - u, E - v
        b0 = 3 * (u1 * u * u - U1 * Uu * Uu)
        b1 = (v1 * u * u + 2 * u1 * u * v) - (V1 * Uu * Uu + 2 * U1 * Uu * Vv)
        b2 = (u1 * v * v + 2 * v1 * u * v) - (U1 * Vv * Vv + 2 * V1 * Uu * Vv)
        b3 = 3 * (v1 * v * v - V1 * Vv * Vv)
        allneg &= (b0 <= 0) & (b1 <= 0) & (b2 <= 0) & (b3 <= 0)
    outside = (_fB_scaled(x0, y0, n, 3) >= 0) | allneg
    return inside, outside


def classify_history(idx, n):
    """idx columns (a, c1, c2, c3, c4); gamma = 1/2. fB' = c1 c2 - (1-c3)(1-c4)."""
    lo = idx
    hi = idx + 1
    def f(c1, c2, c3, c4, N):
        return c1 * c2 - (N - c3) * (N - c4)
    fb_hi = f(hi[:, 1], hi[:, 2], hi[:, 3], hi[:, 4], n)
    fb_lo = f(lo[:, 1], lo[:, 2], lo[:, 3], lo[:, 4], n)
    def fm(a, c):
        q = [a + c[:, i] for i in range(1, 5)]
        return f(q[0], q[1], q[2], q[3], 2 * n)
    inside = (fb_hi < 0) & (fm(lo[:, 0], lo) > 0)
    outside = (fb_lo >= 0) | (fm(hi[:, 0], hi) <= 0)
    return inside, outside


def octree(classify, dim: int, depth: int, chunk: int = 250_000):
    """Level-synchronous subdivision of [0,1/2] x [0,1]^(dim-1).
    Returns counts per level and the rigorous bracket [inside, inside + undecided]."""
    from fractions import Fraction as Fr
    rest = np.array(np.meshgrid(*[[0, 1]] * (dim - 1), indexing="ij")).reshape(dim - 1, -1).T
    parents = np.concatenate([np.zeros((len(rest), 1), np.int64), rest.astype(np.int64)], axis=1)
    lo = Fr(0)
    levels = []
    first = True
    for lvl in range(1, depth + 1):
        n = 1 << lvl
        nin = 0
        keep = []
        for s in range(0, len(parents), chunk):
            part = parents[s:s + chunk] if first else _children(parents[s:s + chunk])
            ins, out = classify(part, n)
            nin += int(ins.sum())
            keep.append(part[~ins & ~out])
        first = False
        parents = np.concatenate(keep) if keep else np.zeros((0, dim), np.int64)
        lo += Fr(nin, n ** dim)
        levels.append({"level": lvl, "inside": nin, "undecided": int(len(parents))})
    hi = lo + Fr(len(parents), (1 << depth) ** dim)
    return {"lower": lo, "upper": hi, "levels": levels, "depth": depth}
