#!/usr/bin/env python3
"""Independent exact audit check of Milojevic-Sudakov Conjecture 1 for m <= M weights.

Written by the auditor WITHOUT reading scripts/ (gen_cert.py, check_cert.py, common.py).
Pure Python + fractions; no numpy/scipy/sympy.

Claim checked: for every w in R^m, w_1 >= ... >= w_m >= 0, sum w = 1, and every p in [0, 1/3],
    mu_p(F_{w,p}) >= p,  F_{w,p} = {S : w(S) >= p}.
(zero weights allowed, so m covers all m' <= m).

Method (covering by closed regions, so ties are harmless):
  * variables d_k = w_k - w_{k+1} >= 0 (w_{m+1} = 0), so w(S) = sum_k c_k(S) d_k with
    c_k(S) = |S cap [k]|, and sum w = sum_k k d_k = 1.  Also 0 <= p <= 1/3.
  * DFS over all 2^m subsets in a fixed order.  For subset S the region is split into
    {w(S) >= p} ("in") and {w(S) <= p} ("out"); these two closed half-spaces cover it.
    If S dominates (prefix counts) an in-set, the region already lies in {w(S) >= p}:
    only "in" is explored; symmetrically for "out".  Otherwise both branches are tried and
    kept iff an exact rational LP says the closed region is nonempty.
  * At a leaf every subset is decided.  In-sets satisfy w(S) >= p, so they really belong
    to F_{w,p}; hence mu_p(F_{w,p}) >= mu_p(In).  We compute the exact LP range
    [pmin, pmax] of p over the closed leaf region and certify
        g(p) = mu_p(In) - p >= 0 on [pmin, pmax]
    using Bernstein coefficients (exact) with de Casteljau subdivision.
"""
import sys
from fractions import Fraction as Fr
from itertools import combinations
from math import comb

import os
PMAX = Fr(os.environ.get('PMAX', '1/3'))  # sanity: PMAX=2/5 must find w=(1/3,1/3,1/3)

# ---------------------------------------------------------------- exact simplex
def simplex(A, b, c, n_eq_art):
    """Minimise c.x s.t. rows A x (+ slack) = b, x >= 0.
    A: list of rows (list of Fr) over the structural variables.
    Rows with index < n_eq_art are equalities needing an artificial; others are
    '<=' rows (b >= 0) that receive a slack.  Returns (status, value).
    status in {'opt','infeasible','unbounded'}.  Bland's rule, exact."""
    nrow = len(A)
    nx = len(A[0]) if A else 0
    # columns: x (nx), slacks (nrow - n_eq_art), artificials (n_eq_art)
    nsl = nrow - n_eq_art
    ncol = nx + nsl + n_eq_art
    T = []
    basis = []
    for i, row in enumerate(A):
        assert b[i] >= 0
        r = list(row) + [Fr(0)] * (nsl + n_eq_art) + [Fr(b[i])]
        if i < n_eq_art:
            r[nx + nsl + i] = Fr(1)
            basis.append(nx + nsl + i)
        else:
            r[nx + (i - n_eq_art)] = Fr(1)
            basis.append(nx + (i - n_eq_art))
        T.append(r)

    def run(cost, allowed):
        # reduced-cost row
        while True:
            z = [Fr(0)] * (ncol + 1)
            for j in range(ncol + 1):
                s = Fr(0)
                for i in range(nrow):
                    cb = cost[basis[i]]
                    if cb:
                        s += cb * T[i][j]
                z[j] = s
            enter = None
            for j in range(ncol):
                if not allowed[j] or j in basis:
                    continue
                if cost[j] - z[j] < 0:
                    enter = j
                    break
            if enter is None:
                return 'opt', z[ncol]
            leave = None
            best = None
            for i in range(nrow):
                a = T[i][enter]
                if a > 0:
                    ratio = T[i][ncol] / a
                    if best is None or ratio < best or (ratio == best and basis[i] < basis[leave]):
                        best, leave = ratio, i
            if leave is None:
                return 'unbounded', None
            piv = T[leave][enter]
            T[leave] = [v / piv for v in T[leave]]
            for i in range(nrow):
                if i != leave and T[i][enter] != 0:
                    f = T[i][enter]
                    Ti, Tl = T[i], T[leave]
                    T[i] = [Ti[j] - f * Tl[j] for j in range(ncol + 1)]
            basis[leave] = enter

    allowed = [True] * ncol
    if n_eq_art:
        cost1 = [Fr(0)] * ncol
        for k in range(n_eq_art):
            cost1[nx + nsl + k] = Fr(1)
        st, val = run(cost1, allowed)
        if val != 0:
            return 'infeasible', None
        # drive artificials out of basis if degenerate
        for i in range(nrow):
            if basis[i] >= nx + nsl:
                for j in range(nx + nsl):
                    if T[i][j] != 0 and j not in basis:
                        piv = T[i][j]
                        T[i] = [v / piv for v in T[i]]
                        for r in range(nrow):
                            if r != i and T[r][j] != 0:
                                f = T[r][j]
                                T[r] = [T[r][jj] - f * T[i][jj] for jj in range(ncol + 1)]
                        basis[i] = j
                        break
        for k in range(n_eq_art):
            allowed[nx + nsl + k] = False
    if c is None:
        return 'opt', Fr(0)
    cost = list(c) + [Fr(0)] * (nsl + n_eq_art)
    return run(cost, allowed)


def region_lp(m, ins, outs, objective):
    """objective: None (feasibility), 'min' or 'max' of p.  Variables (d_1..d_m, p)."""
    nx = m + 1
    A, b = [], []
    A.append([Fr(k + 1) for k in range(m)] + [Fr(0)]); b.append(Fr(1))   # sum k d_k = 1
    A.append([Fr(0)] * m + [Fr(1)]); b.append(PMAX)                       # p <= PMAX (=1/3)
    for S in ins:   # p - w(S) <= 0
        A.append([Fr(-x) for x in pref(S, m)] + [Fr(1)]); b.append(Fr(0))
    for S in outs:  # w(S) - p <= 0
        A.append([Fr(x) for x in pref(S, m)] + [Fr(-1)]); b.append(Fr(0))
    if objective is None:
        c = None
    elif objective == 'min':
        c = [Fr(0)] * m + [Fr(1)]
    else:
        c = [Fr(0)] * m + [Fr(-1)]
    st, val = simplex(A, b, c, 1)
    if st == 'infeasible':
        return None
    assert st == 'opt'
    if objective == 'max':
        val = -val
    return val


_pref_cache = {}
def pref(S, m):
    key = (S, m)
    if key not in _pref_cache:
        cnt, out = 0, []
        for k in range(m):
            if S >> k & 1:
                cnt += 1
            out.append(cnt)
        _pref_cache[key] = out
    return _pref_cache[key]


def dominates(S, T, m):
    """w(S) >= w(T) for every sorted nonneg w  <=>  prefix counts of S >= those of T."""
    a, bb = pref(S, m), pref(T, m)
    return all(x >= y for x, y in zip(a, bb))

# ---------------------------------------------------------------- Bernstein check
def casteljau_split(coef, t):
    """Bernstein coefs on [0,1] -> (left on [0,t], right on [t,1])."""
    n = len(coef) - 1
    left, right = [coef[0]], [coef[-1]]
    cur = list(coef)
    for _ in range(n):
        cur = [(1 - t) * cur[i] + t * cur[i + 1] for i in range(len(cur) - 1)]
        left.append(cur[0]); right.append(cur[-1])
    return left, right[::-1]


def restrict(coef, a, bnd):
    """Bernstein coefficients on [a, bnd] (0 <= a <= bnd <= 1)."""
    if a > 0:
        _, coef = casteljau_split(coef, a)
        bnd = (bnd - a) / (1 - a)
    if bnd < 1:
        coef, _ = casteljau_split(coef, bnd)
    return coef


def nonneg_on(coef, a, bnd, depth=0):
    """True if Bernstein poly is >= 0 on [a,bnd]; False if a point with value < 0 found;
    None if undecided after depth limit."""
    cf = restrict(coef, a, bnd) if depth == 0 else coef
    if min(cf) >= 0:
        return True
    if cf[0] < 0 or cf[-1] < 0:
        return False
    if depth > 40:
        return None
    L, R = casteljau_split(cf, Fr(1, 2))
    r1 = nonneg_on(L, None, None, depth + 1)
    if r1 is False:
        return False
    r2 = nonneg_on(R, None, None, depth + 1)
    if r2 is False:
        return False
    if r1 is None or r2 is None:
        return None
    return True


def gcoef(m, ins):
    N = [0] * (m + 1)
    for S in ins:
        N[bin(S).count('1')] += 1
    return [Fr(N[s], comb(m, s)) - Fr(s, m) for s in range(m + 1)]

# ---------------------------------------------------------------- DFS
def run(m):
    subsets = list(range(1 << m))
    # order: by size, then by "rank sum" (a linear extension-ish; any order is valid)
    subsets.sort(key=lambda S: (bin(S).count('1'), sum(pref(S, m))))
    stats = {'third': 0, 'poly': 0, 'lp': 0, 'leaves': 0, 'forced': 0, 'empty_leaf': 0, 'bad': [], 'undecided': []}
    ins, outs = [], []

    def minimal_ins():
        return [S for S in ins if not any(T != S and dominates(S, T, m) for T in ins)]

    def maximal_outs():
        return [S for S in outs if not any(T != S and dominates(T, S, m) for T in outs)]

    def rec(idx):
        if idx == len(subsets):
            stats['leaves'] += 1
            I, O = minimal_ins(), maximal_outs()
            lo = region_lp(m, I, O, 'min'); hi = region_lp(m, I, O, 'max')
            stats['lp'] += 2
            if lo is None:
                stats['empty_leaf'] += 1
                return
            res = nonneg_on(gcoef(m, ins), lo, hi)
            if res is not True and lo == hi == Fr(1, 3) == PMAX:
                # region forces p = 1/3; 1/3 = 1/n is good (k=1 case of the colouring
                # argument / AEFT), independent of the family.
                stats['third'] += 1
                return
            if res is True:
                stats['poly'] += 1
            if res is not True:
                (stats['bad'] if res is False else stats['undecided']).append(
                    (sorted(ins), lo, hi))
            return
        S = subsets[idx]
        f_in = any(dominates(S, T, m) for T in ins)
        f_out = any(dominates(T, S, m) for T in outs)
        if f_in or f_out:
            stats['forced'] += 1
            # if both, the region lies on the hyperplane; either choice covers it
            (ins if f_in else outs).append(S)
            rec(idx + 1)
            (ins if f_in else outs).pop()
            return
        for lst in (ins, outs):
            lst.append(S)
            stats['lp'] += 1
            if region_lp(m, minimal_ins(), maximal_outs(), None) is not None:
                rec(idx + 1)
            lst.pop()

    rec(0)
    return stats


if __name__ == '__main__':
    import time
    for m in [int(x) for x in sys.argv[1:]]:
        t = time.time()
        st = run(m)
        print(f"m={m}: leaves={st['leaves']} lp={st['lp']} forced={st['forced']} "
              f"poly={st['poly']} third={st['third']} empty={st['empty_leaf']} bad={len(st['bad'])} undecided={len(st['undecided'])} "
              f"time={time.time()-t:.1f}s", flush=True)
        for x in st['bad'][:10]:
            print('  BAD', x)
        for x in st['undecided'][:10]:
            print('  UNDECIDED', x)
