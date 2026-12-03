"""Independent checker for the openloop_optimum certificates (audit2).

Trusts only the raw numbers in certs/openloop.json and certs/openloop_param.json:
the vectors C, the value g, and the dual weights lambda.  It does NOT use the
'structure', 'cycle_indices', 'origin' fields or any project code.  g is compared
with the ABABB / ABABABB drift computed independently in model.py.

Lemma used (proved by hand in AUDIT2.md): if for every action s and every c in C
    r_s + P_s c - g 1 <= sum_j lam_j c_j   (componentwise, lam convex)
then h(pi) = max_c pi.c satisfies pi.r_s + h(pi P_s) <= g + h(pi) on the whole simplex,
hence every open-loop strategy has E[X_T - X_0] <= T g + osc(h).
"""
import json
import sys
import time
from fractions import Fraction as F

import sympy as sp

from model import E, P, r, drift

CERTS = "./projects/parrondo-atlas/research/certs/"


def Q_(x):
    return sp.Rational(F(x).numerator, F(x).denominator)


# ---------------------------------------------------------------- point certs
def check_point(cert):
    e = Q_(cert["eps"])
    seq = cert["seq"]
    g = Q_(cert["g_star"])
    gd = drift(seq, e)
    assert g == gd, ("g mismatch", g, gd)
    C = [sp.Matrix([Q_(x) for x in c]) for c in cert["C"]]
    n = len(C)
    seen = set()
    minslack = None
    for row in cert["dominations"]:
        s, k = row["action"], row["c_index"]
        lam = [Q_(x) for x in row["lam"]]
        assert len(lam) == n and all(x >= 0 for x in lam) and sum(lam) == 1
        v = r(s, e) + P(s, e) * C[k] - g * sp.ones(3, 1)
        rhs = sum((lam[j] * C[j] for j in range(n)), sp.zeros(3, 1))
        d = rhs - v
        assert all(x >= 0 for x in d), (s, k, d)
        for x in d:
            if x > 0:
                minslack = x if minslack is None else min(minslack, x)
        seen.add((s, k))
    assert seen == {(s, k) for s in "AB" for k in range(n)}, "missing rows"
    return n, float(minslack)


# ---------------------------------------------------------------- polynomial sign
def poly(coeffs):
    """coeffs lowest-degree first -> sympy Poly over QQ in E"""
    return sp.Poly(list(reversed([Q_(c) for c in coeffs])), E, domain="QQ")


def nonpos_on(p, a, b):
    """Rigorously decide p <= 0 on the closed interval [a,b] (a<b rationals)."""
    if p.is_zero:
        return True
    # odd-multiplicity part decides sign changes
    _, facs = p.sqf_list()
    q = sp.Poly(1, E, domain="QQ")
    for f, m in facs:
        if m % 2 == 1:
            q = q * f
    nroots = q.count_roots(a, b) if q.degree() > 0 else 0
    # remove endpoint roots
    if q.degree() > 0:
        nroots -= int(q.eval(a) == 0) + int(q.eval(b) == 0)
    if nroots > 0:
        return False
    # constant sign on (a,b) apart from isolated zeros: find a non-root sample
    for k in range(1, 200):
        x = a + (b - a) * sp.Rational(k, 201)
        val = p.eval(x)
        if val != 0:
            return val < 0
    raise RuntimeError("no sample point")


def check_interval(iv, word, delta):
    e0, e1 = Q_(iv["e0"]), Q_(iv["e1"])
    assert e0 < e1
    Qp = poly(iv["Q"])
    gnum = poly(iv["g_num"])
    # Q has constant sign on [e0,e1]
    assert Qp.count_roots(e0, e1) == 0, "Q vanishes"
    sgn = 1 if Qp.eval(e0) > 0 else -1
    # g = g_num/Q equals drift(word) + delta as rational functions
    gw = GSYM[word] + delta
    n_, d_ = sp.fraction(sp.cancel(gw))
    assert sp.expand(gnum.as_expr() * d_ - n_ * Qp.as_expr()) == 0, "g mismatch"
    Cn = [[poly(comp) for comp in c] for c in iv["C_num"]]
    n = len(Cn)
    PA = {s: P(s, E) for s in "AB"}
    RA = {s: r(s, E) for s in "AB"}
    seen = set()
    npoly = 0
    for row in iv["rows"]:
        s, k = row["action"], row["c_index"]
        if "lam" in row:
            lam = [Q_(x) for x in row["lam"]]
        else:
            lam = [sp.Integer(0)] * n
            lam[row["equal_to"]] = sp.Integer(1)
        assert len(lam) == n and all(x >= 0 for x in lam) and sum(lam) == 1
        for i in range(3):
            # Q * (v_i - sum lam_j c_j(i)) ; v = r + P c - g
            expr = Qp * sp.Poly(RA[s][i], E, domain="QQ")
            for j in range(3):
                expr = expr + sp.Poly(PA[s][i, j], E, domain="QQ") * Cn[k][j]
            expr = expr - gnum
            for j in range(n):
                if lam[j] != 0:
                    expr = expr - Cn[j][i] * lam[j]
            # need (v - sum lam c) <= 0  <=>  sgn*expr <= 0
            ok = nonpos_on(expr * sgn, e0, e1)
            npoly += 1
            assert ok, (iv["e0"], s, k, i)
        seen.add((s, k))
    assert seen == {(s, k) for s in "AB" for k in range(n)}, "missing rows"
    return n, npoly


GSYM = {}


def main():
    t = time.time()
    d = json.load(open(CERTS + "openloop.json"))
    for c in d["certificates"]:
        n, ms = check_point(c)
        print(f"point cert eps={c['eps']}: |C|={n}, all 2|C| dominations exact, min strict slack {ms:.4g}, g == independent drift")
    GSYM["ABABB"] = drift("ABABB", E)
    GSYM["ABABABB"] = drift("ABABABB", E)
    print("symbolic drifts ready", round(time.time() - t, 1), "s")
    pd = json.load(open(CERTS + "openloop_param.json"))
    only = sys.argv[1:]  # optional subset of interval indices like ABABB:0
    tot = 0
    for part in pd["parts"]:
        word = part["seq"]
        lo, hi = Q_(part["range"][0]), Q_(part["range"][1])
        ivs = part["intervals"]
        # coverage chaining
        assert Q_(ivs[0]["e0"]) == lo and Q_(ivs[-1]["e1"]) == hi
        for a, b in zip(ivs, ivs[1:]):
            assert Q_(a["e1"]) == Q_(b["e0"])
        for idx, iv in enumerate(ivs):
            if only and f"{word}:{idx}" not in only:
                continue
            assert Q_(iv.get("delta", "0")) == 0
            n, k = check_interval(iv, word, 0)
            tot += k
        print(f"{word}: {len(ivs)} intervals cover [{lo}, {hi}] = [{float(lo):.12g}, {float(hi):.12g}] OK", round(time.time() - t, 1), "s")
    gap = pd["gap"]
    gi = gap["interval"]
    dl = Q_(gap["delta"])
    assert Q_(gi["delta"]) == dl
    n, k = check_interval(gi, gap["seq"], dl)
    tot += k
    print(f"gap [{gi['e0']},{gi['e1']}] certified with g = g_ABABB + {dl}")
    # gap endpoints match the two parts
    assert Q_(gi["e0"]) == Q_(pd["parts"][0]["range"][1]) and Q_(gi["e1"]) == Q_(pd["parts"][1]["range"][0])
    assert Q_(pd["parts"][1]["range"][1]) == sp.Rational(1, 10) and Q_(pd["parts"][0]["range"][0]) == 0
    print(f"ALL OK: {tot} polynomial sign conditions verified exactly; {round(time.time()-t,1)} s")


if __name__ == "__main__":
    main()
