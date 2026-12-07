#!/usr/bin/env python3
"""Stationary (shift-invariant) LP upper bound for C_2(w), w a word over {A,B}.

Variables: a probability measure mu on {A,B}^{H x W} window patterns.
Constraints: sum mu = 1; horizontal consistency (marginal on columns 0..W-2
equals marginal on columns 1..W-1); vertical consistency likewise.
Objective: for each of the 8 directions v, the probability that w appears
starting at a fixed anchor a_v with all cells inside the window.

Any periodic grid gives a feasible mu (uniform over translates) with objective
equal to its concentration, so LP max >= C_2(w).

Bit convention: cell (r,c) is bit r*W+c; bit = 1 means letter 'A'.
Usage: lp2d.py WORD [H W]   (WORD over letters A,B)
Writes dual potentials to dual_<WORD>_<H>x<W>.npz
"""
import sys
import numpy as np
import scipy.sparse as sp
import highspy

DIRS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)]


def placements(word, H, W):
    """For each direction, one anchor so the whole word lies in the window."""
    L = len(word)
    out = []
    for dr, dc in DIRS:
        found = None
        for r in range(H):
            for c in range(W):
                cells = [(r + i * dr, c + i * dc) for i in range(L)]
                if all(0 <= x < H and 0 <= y < W for x, y in cells):
                    found = cells
                    break
            if found:
                break
        assert found, (dr, dc)
        out.append(found)
    return out


def objective(word, H, W):
    N = 1 << (H * W)
    P = np.arange(N, dtype=np.int64)
    obj = np.zeros(N)
    for cells in placements(word, H, W):
        ok = np.ones(N, dtype=bool)
        for (r, c), ch in zip(cells, word):
            bit = (P >> (r * W + c)) & 1
            ok &= (bit == 1) if ch == 'A' else (bit == 0)
        obj += ok
    return obj


def sub_index(H, W, rows, cols):
    """Map every full pattern to the index of its restriction to rows x cols."""
    N = 1 << (H * W)
    P = np.arange(N, dtype=np.int64)
    idx = np.zeros(N, dtype=np.int64)
    k = 0
    for r in rows:
        for c in cols:
            idx |= ((P >> (r * W + c)) & 1) << k
            k += 1
    return idx


def build(word, H, W):
    N = 1 << (H * W)
    hL = sub_index(H, W, range(H), range(0, W - 1))
    hR = sub_index(H, W, range(H), range(1, W))
    vT = sub_index(H, W, range(0, H - 1), range(W))
    vB = sub_index(H, W, range(1, H), range(W))
    nh = 1 << (H * (W - 1))
    nv = 1 << ((H - 1) * W)
    cols = np.arange(N)
    one = np.ones(N)
    Ah = sp.csr_matrix((one, (hL, cols)), shape=(nh, N)) - sp.csr_matrix((one, (hR, cols)), shape=(nh, N))
    Av = sp.csr_matrix((one, (vT, cols)), shape=(nv, N)) - sp.csr_matrix((one, (vB, cols)), shape=(nv, N))
    A = sp.vstack([sp.csr_matrix(one.reshape(1, -1)), Ah, Av]).tocsc()
    b = np.zeros(A.shape[0]); b[0] = 1
    return A, b, objective(word, H, W), (hL, hR, vT, vB, nh, nv)


def solve(word, H, W, verbose=False):
    A, b, c, maps = build(word, H, W)
    h = highspy.Highs()
    h.setOptionValue('output_flag', verbose)
    h.setOptionValue('threads', 1)
    lp = highspy.HighsLp()
    m, n = A.shape
    lp.num_col_ = n; lp.num_row_ = m
    lp.col_cost_ = -c  # maximise
    lp.col_lower_ = np.zeros(n); lp.col_upper_ = np.full(n, highspy.kHighsInf)
    lp.row_lower_ = b; lp.row_upper_ = b
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = A.indptr; lp.a_matrix_.index_ = A.indices; lp.a_matrix_.value_ = A.data
    h.passModel(lp)
    h.run()
    sol = h.getSolution()
    val = -h.getInfo().objective_function_value
    return val, np.array(sol.col_value), np.array(sol.row_dual), c, maps


if __name__ == '__main__':
    word = sys.argv[1]
    H = int(sys.argv[2]) if len(sys.argv) > 2 else len(word)
    W = int(sys.argv[3]) if len(sys.argv) > 3 else H
    val, x, y, c, maps = solve(word, H, W)
    print(f'{word} window {H}x{W}: LP value = {val:.10f}')
    nh, nv = maps[4], maps[5]
    np.savez(f'dual_{word}_{H}x{W}.npz', t=y[0], gh=y[1:1 + nh], gv=y[1 + nh:1 + nh + nv], x=x)
