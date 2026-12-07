#!/usr/bin/env python3
"""Produce an exact rational dual certificate for C_2(ABBB) <= 8/5 on 4x4 windows.

Method:
 1. solve the dual LP  min t  s.t.  obj(X) + gh(L X) - gh(R X) + gv(T X) - gv(B X) <= t
    with HiGHS (interior point, no crossover -> a (near) strictly complementary point);
 2. round potentials to rationals with denominator Q;
 3. find the set E of blocks that are tight (within tol) and project the rounded potentials
    exactly (fractions) onto {E-constraints hold with equality at t = 8/5};
 4. verify all 65536 inequalities exactly; write cert_ABBB.csv.
Bit conventions as lp2d.py (cell (r,c) -> bit 4r+c, 1 = 'A').
"""
import sys
from fractions import Fraction as Fr
import numpy as np
import scipy.sparse as sp
import highspy
import flint
from lp2d import build

W = H = 4
A, b, c, (hL, hR, vT, vB, nh, nv) = build('ABBB', H, W)
N = 1 << 16
nvar = nh + nv + 1  # gh, gv, t
TGT = Fr(8, 5)


def solve_dual(method):
    # rows: t - gh(L) + gh(R) - gv(T) + gv(B) >= obj
    rows = np.repeat(np.arange(N), 5)
    cols = np.stack([np.full(N, nh + nv), hL, hR, nh + vT, nh + vB], 1).ravel()
    vals = np.tile([1.0, -1.0, 1.0, -1.0, 1.0], N)
    M = sp.csr_matrix((vals, (rows, cols)), shape=(N, nvar))
    M.sum_duplicates()
    M = M.tocsc()
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('threads', 1)
    if method == 'ipm':
        h.setOptionValue('solver', 'ipm')
        h.setOptionValue('run_crossover', 'off')
        h.setOptionValue('ipm_optimality_tolerance', 1e-12)
    lp = highspy.HighsLp()
    lp.num_col_ = nvar; lp.num_row_ = N
    cost = np.zeros(nvar); cost[-1] = 1
    lp.col_cost_ = cost
    lb = np.full(nvar, -highspy.kHighsInf); ub = np.full(nvar, highspy.kHighsInf)
    # gauge fixing: potentials are defined up to constants; pin index 0 of each to 0
    lb[0] = ub[0] = 0; lb[nh] = ub[nh] = 0
    lp.col_lower_ = lb; lp.col_upper_ = ub
    lp.row_lower_ = c.astype(float); lp.row_upper_ = np.full(N, highspy.kHighsInf)
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = M.indptr; lp.a_matrix_.index_ = M.indices; lp.a_matrix_.value_ = M.data
    h.passModel(lp)
    h.run()
    y = np.array(h.getSolution().col_value)
    return y


def lhs_float(y):
    gh, gv, t = y[:nh], y[nh:nh + nv], y[-1]
    return c + gh[hL] - gh[hR] + gv[vT] - gv[vB]


def exact_check(gh, gv):
    """gh, gv: lists of Fractions. Return max LHS (Fraction)."""
    D = 1
    for v in list(gh) + list(gv):
        D = D * v.denominator // np.gcd(D, v.denominator)
    D = int(D)
    GH = np.array([int(v * D) for v in gh], dtype=object)
    GV = np.array([int(v * D) for v in gv], dtype=object)
    L = c.astype(np.int64).astype(object) * D + GH[hL] - GH[hR] + GV[vT] - GV[vB]
    m = max(L)
    return Fr(int(m), D), L, D


def main():
    method = sys.argv[1] if len(sys.argv) > 1 else 'ipm'
    y = solve_dual(method)
    print('dual value', y[-1])
    lf = lhs_float(y)
    print('max float LHS', lf.max())
    slack = y[-1] - lf
    for Q in [5, 10, 20, 40, 60, 120, 240, 840, 2520, 10080, 100800]:
        gh = [Fr(round(v * Q), Q) for v in y[:nh]]
        gv = [Fr(round(v * Q), Q) for v in y[nh:nh + nv]]
        m, _, _ = exact_check(gh, gv)
        print('plain rounding Q =', Q, 'max LHS =', m, float(m))
        if m <= TGT:
            return write(gh, gv)
    # projection approach
    for tol in [1e-6, 1e-5, 1e-4]:
        E = np.where(slack < tol)[0]
        print('tight set size', len(E), 'tol', tol)
        Q = 10 ** 6
        g0 = [Fr(round(v * Q), Q) for v in y[:-1]]
        # equations: gh(L)-gh(R)+gv(T)-gv(B) = 8/5 - obj   for X in E; unknown correction d, min-norm
        rows = []
        rhs = []
        for X in E:
            coef = {}
            for idx, s in ((hL[X], 1), (hR[X], -1), (nh + vT[X], 1), (nh + vB[X], -1)):
                coef[idx] = coef.get(idx, 0) + s
            coef = {k: v for k, v in coef.items() if v}
            cur = sum(g0[k] * v for k, v in coef.items())
            rows.append(coef)
            rhs.append(TGT - int(c[X]) - cur)
        # variables involved
        vs = sorted({k for r in rows for k in r})
        pos = {k: i for i, k in enumerate(vs)}
        Em = flint.fmpq_mat(len(rows), len(vs))
        for i, r in enumerate(rows):
            for k, v in r.items():
                Em[i, pos[k]] = v
        R = flint.fmpq_mat(len(rows), 1, [flint.fmpq(x.numerator, x.denominator) for x in rhs])
        # min-norm solution d = E^T z, (E E^T) z = R ; E E^T may be singular -> use row-reduced basis
        rref, rank = Em.transpose().rref() if False else (None, None)
        EEt = Em * Em.transpose()
        try:
            z = EEt.solve(R)
        except Exception:
            # drop dependent rows: pick independent subset greedily via rref of [E | R]
            aug = flint.fmpq_mat(len(rows), len(vs) + 1)
            for i in range(len(rows)):
                for j in range(len(vs)):
                    aug[i, j] = Em[i, j]
                aug[i, len(vs)] = R[i, 0]
            rr, rk = aug.transpose().rref()
            piv = []
            j = 0
            for i in range(rk):
                while rr[i, j] == 0:
                    j += 1
                piv.append(j)
            Es = flint.fmpq_mat(len(piv), len(vs), [Em[i, j] for i in piv for j in range(len(vs))])
            Rs = flint.fmpq_mat(len(piv), 1, [R[i, 0] for i in piv])
            z = (Es * Es.transpose()).solve(Rs)
            Em = Es
        d = Em.transpose() * z
        g = list(g0)
        for k, i in pos.items():
            dv = d[i, 0]
            g[k] = g[k] + Fr(int(dv.p), int(dv.q))
        m, _, _ = exact_check(g[:nh], g[nh:])
        print('projected: max LHS =', m, float(m))
        if m <= TGT:
            return write(g[:nh], g[nh:])
    print('FAILED to rationalise')
    return 1


def pat(code, rows, cols):
    s = []
    for r in range(rows):
        s.append(''.join('A' if (code >> (r * cols + cc)) & 1 else 'B' for cc in range(cols)))
    return '/'.join(s)


def write(gh, gv):
    # in lp2d: horizontal sub-blocks are rows x cols(0..2) indexed bit k = r*3 + cc (k increments over cols then rows)
    with open('cert_ABBB.csv', 'w') as f:
        f.write('# Dual certificate: C_2(ABBB) <= 8/5. H = 4x3 blocks, V = 3x4 blocks; zero entries omitted\n')
        f.write('kind,pattern,value\n')
        for i, v in enumerate(gh):
            if v:
                f.write(f'H,{pat(i, 4, 3)},{v}\n')
        for i, v in enumerate(gv):
            if v:
                f.write(f'V,{pat(i, 3, 4)},{v}\n')
    dens = sorted({v.denominator for v in list(gh) + list(gv)})
    print('written cert_ABBB.csv; nonzeros', sum(1 for v in gh if v) + sum(1 for v in gv if v), 'denominators', dens[:20])
    return 0


if __name__ == '__main__':
    sys.exit(main())
