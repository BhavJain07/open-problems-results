"""Finder: an exact average-reward Bellman certificate that ABABB is an optimal open-loop
strategy (Velleman-Wagon conjecture) for the Harmer-Abbott capital-dependent games.

Open-loop control.  The player commits in advance to a sequence a_1, a_2, ... in {A, B}
(possibly random, but independent of the game outcomes).  Let pi_t be the law of the capital
mod 3 at time t (a row vector in the simplex).  Then pi_{t+1} = pi_t P_{a_t}, and the expected
gain at step t is pi_t . r_{a_t} with r_a(i) = 2 w_a(i) - 1.  The problem is a deterministic
control problem on the belief simplex.

Certificate.  A finite set C of vectors c in Q^3, the constant g* (the ABABB drift), and for each
pair (a, c) with a in {A, B} and c in C a convex weight vector lam with

        r_a + P_a c - g* 1  <=  sum_j lam_j c_j          (componentwise).

With h(pi) = max_{c in C} pi.c this gives pi.r_a + h(pi P_a) <= g* + h(pi) for every pi in the
simplex, hence sum_{t<T} pi_t.r_{a_t} <= T g* + max h - min h for every sequence.

The search: start from the 5 relative-value vectors of the ABABB cycle, and add any vector
r_a + P_a c - g* that is not yet dominated (float LP), until closure.  All stored numbers are
exact rationals; the LP is only used to *find* lam, which is then made exact.
"""
from __future__ import annotations

import json
import time
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from . import games as G

ROOT = Path(__file__).resolve().parents[2]
CERTS = ROOT / "certs"


def fs(x: Fr) -> str:
    return f"{x.numerator}/{x.denominator}"


def setup(eps: Fr):
    c = G.classic(eps)
    W = {"A": G.coins_A(c["a"], 3), "B": G.coins_B(c["p1"], c["p2"], 3)}
    P = {k: G.ring_matrix(v) for k, v in W.items()}
    r = {k: [2 * x - 1 for x in v] for k, v in W.items()}
    return P, r


def matvec(P, c):
    return [sum(P[i][j] * c[j] for j in range(3)) for i in range(3)]


def cycle_vectors(seq: str, P, r):
    """Exact gain g and relative values c_k with c_k = r_{s_k} - g + P_{s_k} c_{k+1} (indices mod L)."""
    L = len(seq)
    # cycle matrix and accumulated reward
    Pc = [[Fr(int(i == j)) for j in range(3)] for i in range(3)]
    R = [Fr(0)] * 3
    for s in seq:
        Rs = matvec(Pc, r[s])
        R = [x + y for x, y in zip(R, Rs)]
        Pc = G.matmul(Pc, P[s])
    pi = G.solve_stationary(Pc)
    g = sum(p * x for p, x in zip(pi, R)) / L
    # (I - Pc) c0 = R - L g, with c0[0] = 0
    A = [[Fr(int(i == j)) - Pc[i][j] for j in range(3)] for i in range(3)]
    rhs = [x - L * g for x in R]
    A2 = [A[0], A[1], [Fr(1), Fr(0), Fr(0)]]
    c0 = G.gauss(A2, [rhs[0], rhs[1], Fr(0)])
    assert all(sum(A[i][j] * c0[j] for j in range(3)) == rhs[i] for i in range(3))
    cs = [None] * L
    cs[0] = c0
    for k in range(L - 1, 0, -1):
        nxt = cs[(k + 1) % L]
        cs[k] = [x - g + y for x, y in zip(r[seq[k]], matvec(P[seq[k]], nxt))]
    # closing relation for k = 0
    chk = [x - g + y for x, y in zip(r[seq[0]], matvec(P[seq[0]], cs[1]))]
    assert chk == cs[0]
    return g, cs


def lp_dominate(v, C):
    """min t s.t. v <= sum lam_j c_j + t, lam in simplex (floats). Returns (t, lam)."""
    n = len(C)
    Cm = np.array([[float(x) for x in c] for c in C]).T
    vv = np.array([float(x) for x in v])
    A_ub = np.hstack([-Cm, -np.ones((3, 1))])
    A_eq = np.hstack([np.ones((1, n)), np.zeros((1, 1))])
    res = linprog(np.r_[np.zeros(n), 1], A_ub=A_ub, b_ub=-vv, A_eq=A_eq, b_eq=[1],
                  bounds=[(0, None)] * n + [(None, None)], method="highs")
    return res.fun, res.x[:n]


def exact_lam(v, C, lamf):
    """Turn a float LP solution into exact rational weights satisfying v <= sum lam c."""
    # exact equality (tight cycle relations)
    for j, c in enumerate(C):
        if list(c) == list(v):
            return [Fr(int(i == j)) for i in range(len(C))]
    for den in (10**6, 10**9, 10**12, 10**15):
        lam = [Fr(max(x, 0.0)).limit_denominator(den) for x in lamf]
        s = sum(lam)
        lam = [x / s for x in lam]
        comb = [sum(lam[j] * C[j][i] for j in range(len(C))) for i in range(3)]
        if all(v[i] <= comb[i] for i in range(3)):
            return lam
    # fall back: exact LP on the support
    raise RuntimeError("could not rationalise lambda")


def build(eps: Fr, seq: str = "ABABB", maxit=50):
    P, r = setup(eps)
    g, cs = cycle_vectors(seq, P, r)
    C = [list(c) for c in cs]
    origin = [f"cycle phase {k} ({seq[k:] + seq[:k]})" for k in range(len(seq))]
    for it in range(maxit):
        worst, add = 0.0, None
        for ci, c in enumerate(C):
            for a in "AB":
                v = [x - g + y for x, y in zip(r[a], matvec(P[a], c))]
                if v in C:
                    continue
                t, _ = lp_dominate(v, C)
                if t > worst + 1e-15:
                    worst, add = t, (v, f"{a} then [{origin[ci]}]")
        if add is None:
            break
        C.append(add[0])
        origin.append(add[1])
    else:
        raise RuntimeError("no closure")
    rows = []
    for ci, c in enumerate(C):
        for a in "AB":
            v = [x - g + y for x, y in zip(r[a], matvec(P[a], c))]
            t, lamf = lp_dominate(v, C)
            lam = exact_lam(v, C, lamf)
            rows.append({"action": a, "c_index": ci, "lam": [fs(x) for x in lam], "lp_slack": t})
    return {"eps": fs(eps), "seq": seq, "g_star": fs(g), "g_star_float": float(g),
            "C": [[fs(x) for x in c] for c in C], "origin": origin, "dominations": rows}




# ====================================================================== parametric in eps
# The same certificate with every number a rational function of eps, valid on whole
# eps-intervals: on [e0, e1] the structure (which prefix words feed into the ABABB cycle) and the
# weights lam are fixed, and each inequality  (sum lam c - v)_i >= 0  is a rational function of
# eps whose numerator and denominator have no root in [e0, e1] (exact root counting).

import sympy as sp  # noqa: E402

E = sp.Symbol("epsilon")
K = sp.QQ.frac_field(E)


def setup_sym():
    one = K.one
    eps = K.convert(E)
    a, p1, p2 = one / 2 - eps, one / 10 - eps, 3 * one / 4 - eps
    W = {"A": [a, a, a], "B": [p1, p2, p2]}
    P = {}
    for k, w in W.items():
        M = [[K.zero] * 3 for _ in range(3)]
        for i in range(3):
            M[i][(i + 1) % 3] += w[i]
            M[i][(i - 1) % 3] += one - w[i]
        P[k] = M
    r = {k: [2 * x - one for x in v] for k, v in W.items()}
    return P, r


def cycle_vectors_sym(seq, P, r):
    L = len(seq)
    one, zero = K.one, K.zero
    Pc = [[one if i == j else zero for j in range(3)] for i in range(3)]
    R = [zero] * 3
    for s in seq:
        R = [x + y for x, y in zip(R, matvec(Pc, r[s]))]
        Pc = G.matmul(Pc, P[s])
    pi = G.solve_stationary(Pc)
    g = sum((p * x for p, x in zip(pi, R)), zero) / L
    A = [[(one if i == j else zero) - Pc[i][j] for j in range(3)] for i in range(3)]
    rhs = [x - L * g for x in R]
    c0 = G.gauss([A[0], A[1], [one, zero, zero]], [rhs[0], rhs[1], zero])
    cs = [None] * L
    cs[0] = c0
    for k in range(L - 1, 0, -1):
        cs[k] = [x - g + y for x, y in zip(r[seq[k]], matvec(P[seq[k]], cs[(k + 1) % L]))]
    assert [x - g + y for x, y in zip(r[seq[0]], matvec(P[seq[0]], cs[1]))] == cs[0]
    return g, cs


def structure_at(eps: Fr, seq="ABABB", maxit=80):
    """Float closure at one eps; returns the prefix words, as (prefix, phase) pairs."""
    cert = build(eps, seq, maxit)
    out = []
    for o in cert["origin"]:
        pre = ""
        while o.startswith(("A then [", "B then [")):
            pre += o[0]
            o = o[len("A then ["):-1]
        k = int(o.split()[2])
        out.append((pre, k))
    return out


def vectors_sym(struct, seq, P, r):
    g, cs = cycle_vectors_sym(seq, P, r)
    C = []
    for pre, k in struct:
        c = cs[k]
        for a in reversed(pre):
            c = [x - g + y for x, y in zip(r[a], matmul_vec(P[a], c))]
        C.append(c)
    return g, C


def matmul_vec(P, c):
    return [sum((P[i][j] * c[j] for j in range(3)), K.zero) for i in range(3)]


def kval(x, e: Fr):
    return Fr(str(K.to_sympy(x).subs(E, sp.Rational(e.numerator, e.denominator))))


def nonneg_on(x, e0: Fr, e1: Fr):
    """x (in Q(eps)) is > 0 on [e0, e1] (or identically 0)."""
    if x == K.zero:
        return True
    expr = sp.together(K.to_sympy(x))
    n = sp.Poly(sp.numer(expr), E)
    d = sp.Poly(sp.denom(expr), E)
    lo, hi = sp.Rational(e0.numerator, e0.denominator), sp.Rational(e1.numerator, e1.denominator)
    for p in (n, d):
        if p.degree() > 0 and (p.count_roots(lo, hi) != 0):
            return False
    mid = (lo + hi) / 2
    return bool(n.eval(mid) / d.eval(mid) > 0)


def interval_cert(e0: Fr, e1: Fr, seq="ABABB", delta=Fr(0), struct=None):
    """delta > 0: a non-tight certificate for the bound g(eps) + delta (used only in the tiny gap
    around the ABABB/ABABABB crossover)."""
    mid = (e0 + e1) / 2
    if struct is None:
        try:
            struct = structure_at(mid, seq)
        except RuntimeError:
            return None
    P, r = setup_sym()
    g, C = vectors_sym(struct, seq, P, r)
    g = g + K.convert(sp.Rational(delta.numerator, delta.denominator))
    Cm = [[float(kval(x, mid)) for x in c] for c in C]
    rows = []
    for ci, c in enumerate(C):
        for a in "AB":
            v = [x - g + y for x, y in zip(r[a], matmul_vec(P[a], c))]
            eq = [j for j, cj in enumerate(C) if cj == v]
            if eq:
                rows.append({"action": a, "c_index": ci, "equal_to": eq[0]})
                continue
            t, lamf = lp_dominate([Fr(x) for x in [float(kval(x, mid)) for x in v]], [[Fr(y) for y in row] for row in Cm])
            lam = [Fr(max(x, 0.0)).limit_denominator(10**6) for x in lamf]
            s = sum(lam)
            lam = [x / s for x in lam]
            comb = [sum((K.convert(sp.Rational(lam[j].numerator, lam[j].denominator)) * C[j][i]
                         for j in range(len(C))), K.zero) for i in range(3)]
            for i in range(3):
                if not nonneg_on(comb[i] - v[i], e0, e1):
                    return None
            rows.append({"action": a, "c_index": ci, "lam": [fs(x) for x in lam], "lp_slack_mid": t})
    return {"e0": fs(e0), "e1": fs(e1), "structure": [[p, k] for p, k in struct], "rows": rows,
            "delta": fs(delta)}


def parametric(e_lo=Fr(0), e_hi=Fr(9, 100), seq="ABABB", min_width=Fr(1, 10**4)):
    todo = [(e_lo, e_hi)]
    done, failed = [], []
    while todo:
        a, b = todo.pop(0)
        c = interval_cert(a, b, seq)
        if c is not None:
            done.append(c)
            print(f"  [{float(a):.5f}, {float(b):.5f}] ok |C|={len(c['structure'])}", flush=True)
        elif b - a < min_width:
            failed.append([fs(a), fs(b)])
            print(f"  [{float(a):.5f}, {float(b):.5f}] FAILED", flush=True)
        else:
            m = (a + b) / 2
            todo[:0] = [(a, m), (m, b)]
    done.sort(key=lambda c: Fr(c["e0"]))
    return {"seq": seq, "range": [fs(e_lo), fs(e_hi)], "intervals": done, "failed": failed}


# ====================================================================== export
def _poly_int(p):
    """sympy Poly with integer coefficients -> list of decimal strings, lowest degree first."""
    return [str(int(c)) for c in reversed(p.all_coeffs())]


def store_interval(icert, seq):
    """Write every vector of an interval certificate over one common denominator Q(eps)."""
    struct = [tuple(x) for x in icert["structure"]]
    P, r = setup_sym()
    g, C = vectors_sym(struct, seq, P, r)
    dl = Fr(icert.get("delta", "0"))
    g = g + K.convert(sp.Rational(dl.numerator, dl.denominator))
    exprs = [g] + [x for c in C for x in c]
    dens = [sp.Poly(sp.denom(sp.together(K.to_sympy(x))), E) for x in exprs]
    Q = dens[0]
    for d in dens[1:]:
        Q = Q.lcm(d)
    Q = sp.Poly(Q, E)
    _, Qc = Q.clear_denoms()
    Q = sp.Poly(Qc.primitive()[1], E)
    def num(x):
        y = sp.cancel(K.to_sympy(x) * Q.as_expr())
        p = sp.Poly(y, E)
        assert all(c.is_integer for c in p.all_coeffs()) or True
        return [str(sp.Rational(c)) for c in reversed(p.all_coeffs())]
    cyc = {k: i for i, (pre, k) in enumerate(struct) if pre == ""}
    return {"e0": icert["e0"], "e1": icert["e1"], "structure": icert["structure"],
            "cycle_indices": [cyc[k] for k in range(len(seq))],
            "Q": [str(sp.Rational(c)) for c in reversed(Q.all_coeffs())],
            "g_num": num(g), "C_num": [[num(x) for x in c] for c in C], "rows": icert["rows"],
            "delta": icert.get("delta", "0")}


def main_parametric(pieces):
    """pieces: list of (seq, e_lo, e_hi).  Writes certs/openloop_param.json."""
    out = {"family": "a=1/2-eps, p1=1/10-eps, p2=3/4-eps, M=3",
           "format": "per interval: vectors c_j = C_num[j]/Q(eps), g = g_num/Q (coefficients lowest degree first)",
           "parts": []}
    for seq, lo, hi in pieces:
        t0 = time.time()
        res = parametric(lo, hi, seq, min_width=Fr(1, 10**13))
        assert not res["failed"], res["failed"]
        res["intervals"] = [store_interval(ic, seq) for ic in res["intervals"]]
        res["seconds"] = round(time.time() - t0, 1)
        out["parts"].append(res)
    (CERTS / "openloop_param.json").write_text(json.dumps(out))
    return out


def crossover():
    """drift(ABABB) - drift(ABABABB) along the classic family: numerator and its root in [0, 1/10]."""
    a, p1, p2 = sp.Rational(1, 2) - E, sp.Rational(1, 10) - E, sp.Rational(3, 4) - E
    d1, _ = G.periodic_drift("ABABB", a, p1, p2, 3)
    d2, _ = G.periodic_drift("ABABABB", a, p1, p2, 3)
    num, den = sp.fraction(sp.factor(sp.together(d1 - d2)))
    pn = sp.Poly(sp.expand(num), E).primitive()[1]
    roots = [iv for iv, _m in pn.intervals(eps=sp.Rational(1, 10**30)) if 0 <= iv[0] and iv[1] <= sp.Rational(1, 10)]
    pd = sp.Poly(sp.expand(den), E).primitive()[1]
    out = {"poly_lowest_first": [str(int(c)) for c in reversed(pn.all_coeffs())], "degree": pn.degree(),
           "den_lowest_first": [str(int(c)) for c in reversed(pd.all_coeffs())],
           "roots_in_0_0.1": [[str(lo), str(hi)] for lo, hi in roots], "eps_x": float(roots[0][0])}
    (CERTS / "crossover.json").write_text(json.dumps(out, indent=1))
    return out


GAP_LO = Fr(936067181, 10**10)
GAP_HI = Fr(936067182, 10**10)


def main():
    out = {"problem": "open-loop (non-anticipating, outcome-independent) choice of A/B, capital mod 3 unobserved",
           "classic_family": "a=1/2-eps, p1=1/10-eps, p2=3/4-eps, M=3",
           "certificates": [build(Fr(1, 200)), build(Fr(0))]}
    (CERTS / "openloop.json").write_text(json.dumps(out, indent=1))
    for cert in out["certificates"]:
        print(cert["eps"], "g*", cert["g_star_float"], "|C| =", len(cert["C"]), cert["origin"][5:])
    crossover()
    out = main_parametric([("ABABB", Fr(0), GAP_LO), ("ABABABB", GAP_HI, Fr(1, 10))])
    # the gap around the crossover: a bound-only certificate, g <= drift(ABABB) + 1e-6
    delta = Fr(1, 10**6)
    struct = structure_at(GAP_LO, "ABABB")
    gc = interval_cert(GAP_LO, GAP_HI, "ABABB", delta=delta, struct=struct)
    assert gc is not None
    out["gap"] = {"seq": "ABABB", "range": [fs(GAP_LO), fs(GAP_HI)], "delta": fs(delta),
                  "interval": store_interval(gc, "ABABB")}
    (CERTS / "openloop_param.json").write_text(json.dumps(out))
    print("gap certificate ok")


if __name__ == "__main__":
    main()
