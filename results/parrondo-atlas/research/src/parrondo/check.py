"""Independent checker. Shares no code with games.py / derive.py / volume.py.

Everything is exact: fractions.Fraction, Python integers, a hand-written Sturm
sequence, sympy only for symbolic identities, and the external z3 binary.
"""
from __future__ import annotations

import itertools
import json
import random
import shutil
import subprocess
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np

CERTS = Path(__file__).resolve().parents[2] / "certs"


def load(name):
    return json.loads((CERTS / name).read_text())


def F(s: str) -> Fr:
    return Fr(s)


# ------------------------------------------------------------------ exact Markov tools (checker's own)

def tree_drift(w):
    """Ring walk drift from the Markov-chain-tree formula (no linear solve)."""
    M = len(w)
    l = [1 - x for x in w]
    pis = []
    for i in range(M):
        t = Fr(0)
        for k in range(M):
            term = Fr(1)
            for j in range(1, k + 1):
                term *= w[(i - j) % M]
            for j in range(1, M - k):
                term *= l[(i + j) % M]
            t += term
        pis.append(t)
    Zs = sum(pis)
    return sum(p * (wi - li) for p, wi, li in zip(pis, w, l)) / Zs, [p / Zs for p in pis]


def stationary_power_free(P):
    """Stationary vector by Cramer-style cofactors of (I - P): pi_j proportional to the
    j-th principal minor of (I - P) (valid for an irreducible chain)."""
    n = len(P)
    A = [[(1 if i == j else 0) - P[i][j] for j in range(n)] for i in range(n)]
    def det(m):
        m = [r[:] for r in m]
        d = Fr(1)
        k = len(m)
        for c in range(k):
            p = next((r for r in range(c, k) if m[r][c] != 0), None)
            if p is None:
                return Fr(0)
            if p != c:
                m[c], m[p] = m[p], m[c]
                d = -d
            d *= m[c][c]
            for r in range(c + 1, k):
                f = m[r][c] / m[c][c]
                for cc in range(c, k):
                    m[r][cc] -= f * m[c][cc]
        return d
    minors = []
    for j in range(n):
        sub = [[A[r][c] for c in range(n) if c != j] for r in range(n) if r != j]
        minors.append(det(sub))
    s = sum(minors)
    return [x / s for x in minors]


def ring_P(w):
    M = len(w)
    P = [[Fr(0)] * M for _ in range(M)]
    for i in range(M):
        P[i][(i + 1) % M] += w[i]
        P[i][(i - 1) % M] += 1 - w[i]
    return P


def seq_drift(seq, a, p1, p2, M=3):
    W = {"A": [a] * M, "B": [p1] + [p2] * (M - 1)}
    Ps = {k: ring_P(v) for k, v in W.items()}
    P = None
    for s in seq:
        Q = Ps[s]
        P = Q if P is None else [[sum(P[i][t] * Q[t][j] for t in range(M)) for j in range(M)] for i in range(M)]
    pi = stationary_power_free(P)
    tot = Fr(0)
    v = pi
    for s in seq:
        tot += sum(v[i] * (2 * W[s][i] - 1) for i in range(M))
        v = [sum(v[i] * Ps[s][i][j] for i in range(M)) for j in range(M)]
    return tot / len(seq)


def history_drift(c):
    P = [[Fr(0)] * 4 for _ in range(4)]
    for s in range(4):
        P[s][2 * (s & 1) + 1] += c[s]
        P[s][2 * (s & 1)] += 1 - c[s]
    pi = stationary_power_free(P)
    return sum(pi[s] * (2 * c[s] - 1) for s in range(4))


# ------------------------------------------------------------------ polynomials over Q (checker's own)

def pev(p, x):
    """p: coefficients highest-first (Fractions)."""
    r = Fr(0)
    for c in p:
        r = r * x + c
    return r


def pstrip(p):
    i = 0
    while i < len(p) - 1 and p[i] == 0:
        i += 1
    return p[i:]


def prem(a, b):
    a = list(a)
    while len(a) >= len(b) and any(a):
        f = a[0] / b[0]
        for i in range(len(b)):
            a[i] -= f * b[i]
        a = a[1:]
    return pstrip(a) if a else [Fr(0)]


def pderiv(p):
    n = len(p) - 1
    return [c * (n - i) for i, c in enumerate(p[:-1])] or [Fr(0)]


def sturm_count(p, lo, hi):
    """Number of distinct real roots of p in (lo, hi] (Sturm's theorem)."""
    p = pstrip([Fr(c) for c in p])
    seq = [p, pderiv(p)]
    while len(seq[-1]) > 1 or seq[-1][0] != 0:
        r = prem(seq[-2], seq[-1])
        if r == [Fr(0)]:
            break
        seq.append([-c for c in r])
    def V(x):
        vals = [pev(q, x) for q in seq]
        vals = [v for v in vals if v != 0]
        return sum(1 for u, v in zip(vals, vals[1:]) if (u > 0) != (v > 0))
    return V(lo) - V(hi)


def pmul(a, b):
    out = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def padd(a, b):
    n = max(len(a), len(b))
    a = [Fr(0)] * (n - len(a)) + list(a)
    b = [Fr(0)] * (n - len(b)) + list(b)
    return [x + y for x, y in zip(a, b)]


def lin(c0, c1):
    """c1*x + c0 as highest-first."""
    return [Fr(c1), Fr(c0)]


# ------------------------------------------------------------------ checks

def check_baseline():
    b = load("baseline.json")
    ok = True
    details = []
    for label, eps in (("eps_0.005", Fr(1, 200)), ("eps_0", Fr(0))):
        a, p1, p2 = Fr(1, 2) - eps, Fr(1, 10) - eps, Fr(3, 4) - eps
        row = b["cases"][label]
        dB, piB = tree_drift([p1, p2, p2])
        h = Fr(1, 2)
        dM, piM = tree_drift([h * a + h * p1, h * a + h * p2, h * a + h * p2])
        ok &= F(row["A"]["drift"]) == 2 * a - 1
        ok &= F(row["B"]["drift"]) == dB and [F(x) for x in row["B"]["pi"]] == piB
        ok &= F(row["mix_1/2"]["drift"]) == dM and [F(x) for x in row["mix_1/2"]["pi"]] == piM
        for s in ("AB", "AAB", "ABB", "AABB", "ABABB"):
            ok &= F(row[s]["drift"]) == seq_drift(s, a, p1, p2)
        details.append(f"{label}: B {float(dB):+.6f}, mix {float(dM):+.6f}, pi0(B) {float(piB[0]):.5f}")
    e0 = b["cases"]["eps_0"]
    lit = (F(e0["B"]["pi"][0]) == Fr(5, 13) and F(e0["mix_1/2"]["pi"][0]) == Fr(245, 709)
           and F(e0["mix_1/2"]["p_win"]) == Fr(727, 1418) and F(e0["B"]["drift"]) == 0)
    e5 = b["cases"]["eps_0.005"]
    lab = round(float(F(e5["B"]["pi"][0])), 4) == 0.3836
    signs = (F(e5["A"]["drift"]) < 0 and F(e5["B"]["drift"]) < 0 and F(e5["mix_1/2"]["drift"]) > 0
             and F(e5["ABB"]["drift"]) > 0 and F(e5["AABB"]["drift"]) > 0)
    # history game (PHA 2000)
    hh = b["history"]
    eps = Fr(3, 1000)
    c = [Fr(9, 10) - eps, Fr(1, 4) - eps, Fr(1, 4) - eps, Fr(7, 10) - eps]
    hok = (F(hh["Bprime_drift"]) == history_drift(c) < 0
           and F(hh["mix_1/2_drift"]) == history_drift([(Fr(1, 2) - eps + x) / 2 for x in c]) > 0
           and F(hh["Bprime_drift_eps0"]) == history_drift([x + eps for x in c]) == 0)
    passed = bool(ok and lit and lab and signs and hok)
    details.append(f"literature 5/13, 245/709, 727/1418: {lit}; lab 38.36%: {lab}; signs: {signs}; history: {hok}")
    return passed, "; ".join(details)


def check_ring_identity():
    import sympy as sp
    data = load("ring_identity.json")
    ok = True
    for item in data:
        M = item["M"]
        w = sp.symbols(f"w0:{M}", positive=True)
        l = sp.symbols(f"l0:{M}", positive=True)
        loc = {str(s): s for s in (*w, *l)}
        pis = [sp.sympify(p, locals=loc) for p in item["pi_unnormalised"]]
        Z = sp.sympify(item["Z"], locals=loc)
        # (i) balance equations of the walk with rates w_i (forward), l_i (back) -- exact identity
        for i in range(M):
            lhs = pis[i] * (w[i] + l[i])
            rhs = pis[(i - 1) % M] * w[(i - 1) % M] + pis[(i + 1) % M] * l[(i + 1) % M]
            ok &= sp.expand(lhs - rhs) == 0
        ok &= sp.expand(Z - sum(pis)) == 0
        # (ii) Lemma 1 (telescoping, proved for all M in the paper): the probability current across
        # every edge i -> i+1 is the same, pi_i w_i - pi_{i+1} l_{i+1} = prod w - prod l
        for i in range(M):
            ok &= sp.expand(pis[i] * w[i] - pis[(i + 1) % M] * l[(i + 1) % M] - (sp.prod(w) - sp.prod(l))) == 0
        # (iii) hence the drift identity
        cur = sum(pis[i] * (w[i] - l[i]) for i in range(M))
        ok &= sp.expand(cur - M * (sp.prod(w) - sp.prod(l))) == 0
        # (iv) Z has only positive coefficients (so Z > 0 on the open box)
        ok &= all(c > 0 for c in sp.Poly(Z, *w, *l).coeffs())
    return bool(ok), f"edge-current lemma, balance, drift identity and Z>0 verified symbolically for M = {[d['M'] for d in data]} (all M: telescoping proof)"


def _family_coins(eps):
    return Fr(1, 2) - eps, Fr(1, 10) - eps, Fr(3, 4) - eps


def _mix_poly_eps(gamma):
    """f_mix along the classic family as a polynomial in eps (checker's own expansion)."""
    a = lin(Fr(1, 2), -1)
    p1 = lin(Fr(1, 10), -1)
    p2 = lin(Fr(3, 4), -1)
    q0 = padd([gamma * c for c in a], [(1 - gamma) * c for c in p1])
    q = padd([gamma * c for c in a], [(1 - gamma) * c for c in p2])
    one = [Fr(1)]
    l0 = padd(one, [-c for c in q0])
    l = padd(one, [-c for c in q])
    return pstrip(padd(pmul(q0, pmul(q, q)), [-c for c in pmul(l0, pmul(l, l))]))


def _prim(p):
    p = pstrip([Fr(c) for c in p])
    lead = p[0]
    return [c / lead for c in p]


def check_eps_thresholds():
    d = load("eps_thresholds.json")
    out = []
    ok = True
    # B loses for all 0 < eps < 1/10: fB(eps) has no root there and is negative at 1/20
    fB = [Fr(int(c)) for c in d["fB_poly"]]
    a, p1, p2 = _family_coins(Fr(1, 20))
    ok &= sturm_count(fB, Fr(0), Fr(1, 10)) == 0 and (pev(fB, Fr(1, 20)) > 0) == (p1 * p2 * p2 - (1 - p1) * (1 - p2) ** 2 > 0)
    ok &= p1 * p2 * p2 - (1 - p1) * (1 - p2) ** 2 < 0
    res = {}
    for it in d["items"]:
        poly = [Fr(int(c)) for c in it["poly"]]
        name = it["name"]
        lo, hi = (F(x) for x in it["roots"][-1])
        if name == "random 50/50 mixture":
            mine = _mix_poly_eps(Fr(1, 2))
            ok &= _prim(mine) == _prim(poly)
            # mixture coins decrease in eps and fB is increasing, so f_mix is decreasing: one threshold
            n_roots = sturm_count(poly, Fr(0), Fr(1, 10))
            ok &= n_roots == 1 and pev(mine, lo) > 0 > pev(mine, hi)
        else:
            den = [Fr(int(c)) for c in it["den"]]
            # identity drift(eps) = k * poly/den.  Degree bound (PAPER, Lemma 3): with the cofactor
            # solver, drift = N/Dt where Dt = sum of the principal 2x2 minors of I - P_word has
            # degree <= 2L and N has degree <= 3L (each P entry is linear in eps).  So
            # N*den - k*poly*Dt has degree <= max(3L + deg den, deg poly + 2L); it vanishes
            # identically once it vanishes at one more point than that (k is fixed by the first point).
            L = len(name)
            npts = max(3 * L + len(den) - 1, len(poly) - 1 + 2 * L) + 2
            ks = set()
            for t in range(1, npts + 1):
                ee = Fr(t, 1000 * npts + 7)
                dv = seq_drift(name, *_family_coins(ee))
                ks.add(dv * pev(den, ee) / pev(poly, ee) if pev(poly, ee) != 0 else None)
            ok &= len(ks) == 1 and None not in ks
            ok &= sturm_count(den, Fr(0), Fr(1, 10)) == 0
            n_roots = sturm_count(poly, Fr(0), Fr(1, 10))
            if name == "AB":
                # drift is 0 at eps = 0 exactly and negative throughout (0, 1/10)
                ok &= n_roots == 0 and seq_drift("AB", *_family_coins(Fr(0))) == 0
                ok &= seq_drift("AB", *_family_coins(Fr(1, 200))) < 0
                res[name] = "loses for every 0<eps<1/10 (fair at eps=0)"
                continue
            ok &= n_roots == 1 and seq_drift(name, *_family_coins(lo)) > 0 > seq_drift(name, *_family_coins(hi))
            ok &= seq_drift(name, *_family_coins(Fr(1, 10**6))) > 0
        res[name] = f"wins iff 0<eps<{float(lo):.7f} (root width {float(hi - lo):.1e})"
        ok &= hi - lo < Fr(1, 10**20)
    # best tolerance over all gamma
    em = d["eps_max_any_gamma"]
    elo, gw = F(em["witness"]["eps"]), F(em["witness"]["gamma"])
    ehi = F(em["no_gamma_at_eps"])
    def fmix(eps, gam):
        a, p1, p2 = _family_coins(eps)
        q0, q = gam * a + (1 - gam) * p1, gam * a + (1 - gam) * p2
        return q0 * q * q - (1 - q0) * (1 - q) ** 2
    ok &= fmix(elo, gw) > 0
    # at ehi, f_mix as a cubic in gamma has no root in [0,1] and is negative at gamma=0
    a, p1, p2 = _family_coins(ehi)
    q0 = lin(p1, a - p1)
    q = lin(p2, a - p2)
    one = [Fr(1)]
    g3 = pstrip(padd(pmul(q0, pmul(q, q)), [-c for c in pmul(padd(one, [-c for c in q0]), pmul(padd(one, [-c for c in q]), padd(one, [-c for c in q])))]))
    ok &= sturm_count(g3, Fr(-1, 10**30), Fr(1)) == 0 and pev(g3, Fr(0)) < 0
    ok &= ehi - elo < Fr(1, 10**9)
    import sympy as sp
    # closed form: eps_max = sqrt((37 sqrt(185) - 503)/1352), a root of 114244 e^4 + 85007 e^2 - 16
    cf = sp.sqrt((37 * sp.sqrt(185) - 503) / sp.Integer(1352))
    ok &= sp.expand(114244 * cf**4 + 85007 * cf**2 - 16) == 0
    ok &= bool(sp.Rational(elo.numerator, elo.denominator) < cf < sp.Rational(ehi.numerator, ehi.denominator))
    res["any gamma"] = f"some mixture wins iff eps < {float(elo):.9f} (+{float(ehi - elo):.0e}); gamma* ~ {float(gw):.5f}"
    return bool(ok), "; ".join(f"{k}: {v}" for k, v in res.items()), res


def check_optimal_gamma():
    import sympy as sp
    d = load("optimal_gamma.json")
    ok = True
    msgs = []
    g = sp.Symbol("gamma")
    for label, eps in (("eps_0.005", Fr(1, 200)), ("eps_0", Fr(0))):
        it = d[label]
        a, p1, p2 = (sp.Rational(x.numerator, x.denominator) for x in _family_coins(eps))
        w = [g * a + (1 - g) * p for p in (p1, p2, p2)]
        l = [1 - x for x in w]
        # drift from the ring-current formula, checker's own symbolic build
        pis = []
        for i in range(3):
            t = 0
            for k in range(3):
                term = 1
                for j in range(1, k + 1):
                    term *= w[(i - j) % 3]
                for j in range(1, 3 - k):
                    term *= l[(i + j) % 3]
                t += term
            pis.append(t)
        D = sp.together(3 * (sp.prod(w) - sp.prod(l)) / sum(pis))
        num = sp.fraction(sp.together(sp.diff(D, g)))[0]
        Pn = [Fr(int(c.p), int(c.q)) for c in sp.Poly(sp.expand(num), g).all_coeffs()]
        fac = [Fr(int(c)) for c in it["factor_poly"]]
        lo, hi = (F(x) for x in it["root"])
        # the certified root of the factor is a root of D'; D' has exactly one root in (0,1); sign + then -
        ok &= sturm_count(fac, lo, hi) == 1
        ok &= prem(Pn, fac) == [Fr(0)]          # the certified polynomial divides D'
        ok &= sturm_count(Pn, Fr(0), Fr(1)) == 1
        ok &= pev(Pn, lo) * pev(Pn, hi) < 0 and pev(Pn, Fr(0)) * pev(Pn, Fr(1)) < 0
        Dl = sp.lambdify(g, D, "sympy")
        dlo = Dl(sp.Rational(lo.numerator, lo.denominator))
        ok &= bool(sp.diff(D, g).subs(g, sp.Rational(1, 100)) > 0)
        ok &= hi - lo < Fr(1, 10**25)
        if label == "eps_0":
            # closed form by radicals: gamma* = 1 - sqrt(11638 - 286 sqrt(1609))/22
            cf = 1 - sp.sqrt(11638 - 286 * sp.sqrt(1609)) / 22
            ok &= sp.expand(11 * cf**4 - 44 * cf**3 - 463 * cf**2 + 1014 * cf - 338) == 0
            ok &= bool(sp.Rational(lo.numerator, lo.denominator) < cf < sp.Rational(hi.numerator, hi.denominator))
        msgs.append(f"{label}: gamma* = {float(lo):.10f} (root of {'/'.join(it['factor_poly'])}), max drift {float(dlo):.6f}")
    el = check_ethier_lee_gamma()
    ok &= el
    msgs.append(f"D(gamma) = Ethier-Lee 2009 closed form at rho=1/3, odd in gamma-1: {el}")
    return bool(ok), "; ".join(msgs)


def check_z3():
    d = load("z3_fairmix.json")
    z3bin = shutil.which("z3") or "/opt/homebrew/bin/z3"
    ok = True
    n = 0
    for it in d:
        r = subprocess.run([z3bin, str(CERTS / it["file"])], capture_output=True, text=True, timeout=120)
        ok &= r.stdout.strip().splitlines()[0] == "unsat"
        n += 1
    # independent re-encoding (checker side, t = 1 - gamma, A coin 1/2 written as 1/2 + t(x - 1/2)),
    # so a wrong producer encoding would not go unnoticed
    import z3
    indep = 0
    for M in range(3, 9):
        for win in (True, False):
            x, y, t = z3.Reals("x y t")
            s_ = z3.Solver()
            s_.set("timeout", 60000)
            q0 = z3.RealVal(1) / 2 + t * (x - z3.RealVal(1) / 2)
            q = z3.RealVal(1) / 2 + t * (y - z3.RealVal(1) / 2)
            s_.add(0 < x, x < 1, 0 < y, y < 1, 0 < t, t < 1)
            s_.add(x * y ** (M - 1) - (1 - x) * (1 - y) ** (M - 1) == 0)
            fm = q0 * q ** (M - 1) - (1 - q0) * (1 - q) ** (M - 1)
            s_.add(*( [x < z3.RealVal(1) / 2, fm <= 0] if win else [x > z3.RealVal(1) / 2, fm >= 0] ))
            indep += s_.check() == z3.unsat
    ok &= indep == 12
    # also the M = 2 negative: drift of the mixture is a convex combination (exact symbolic check)
    import sympy as sp
    a, p1, p2, gm = sp.symbols("a p1 p2 gamma")
    q0, q1 = gm * a + (1 - gm) * p1, gm * a + (1 - gm) * p2
    m2 = sp.expand((q0 * q1 - (1 - q0) * (1 - q1)) - (gm * (2 * a - 1) + (1 - gm) * (p1 + p2 - 1))) == 0
    return bool(ok and m2 and n == 12), f"z3 binary returns unsat for all {n} saved negated statements and an independent checker-side encoding is unsat in {indep}/12 (M=3..8, both signs); M=2 mixture drift = convex combination: {m2}"


def primitive_necklaces(Lmax):
    for L in range(1, Lmax + 1):
        for t in itertools.product((0, 1), repeat=L):
            rots = [t[i:] + t[:i] for i in range(L)]
            if t != min(rots) or rots.count(t) > 1:
                continue
            yield "".join("AB"[x] for x in t)


def check_periodic():
    d = load("periodic.json")
    ok = True
    msgs = []
    for label, eps in (("eps_0.005", Fr(1, 200)), ("eps_0", Fr(0))):
        it = d[label]
        a, p1, p2 = _family_coins(eps)
        best, bests, n, nwin = None, None, 0, 0
        for s in primitive_necklaces(it["Lmax"]):
            v = seq_drift(s, a, p1, p2)
            n += 1
            nwin += v > 0
            if best is None or v > best:
                best, bests = v, s
        top = it["top"][0]
        ok &= n == it["n_sequences"] and bests == top["seq"] and F(top["drift"]) == best
        msgs.append(f"{label}: {n} primitive sequences, best {bests} drift {float(best):.6f}, {nwin} win")
    return bool(ok), "; ".join(msgs)


# ------------------------------------------------------------------ volumes by columns (different algorithm)

def _cdiv(a, b):
    return -((-a) // b)


def columns_gamma_half(M, depth):
    """Uniform grid at level n = 2^depth. For each column (a-cell, p2-cell) the p1-cells that are
    inside / not-outside form intervals with closed-form integer endpoints (fB and fmix are linear in p1)."""
    n = 1 << depth
    G, g = 2, 1
    D = G * n
    assert D ** M * 4 < 2**63
    iy = np.arange(n, dtype=np.int64)
    inside_tot = 0
    notout_tot = 0
    for ia in range(n // 2):
        # inside: fB(x+1, iy+1) < 0  <=>  (x+1)*S < n*R   ;  fmix(ia, x, iy) > 0  <=> Q0*S' > D*R'
        Y = iy + 1
        S = Y ** (M - 1) + (n - Y) ** (M - 1)
        R = (n - Y) ** (M - 1)
        xB_hi = (n * R - 1) // S - 1                       # largest x with (x+1) S < n R
        Q = g * ia + (G - g) * iy
        Sp = Q ** (M - 1) + (D - Q) ** (M - 1)
        Rp = (D - Q) ** (M - 1)
        Q0min = (D * Rp) // Sp + 1                          # smallest Q0 with Q0 S' > D R'
        xm_lo = _cdiv(Q0min - g * ia, G - g)
        lo = np.maximum(xm_lo, 0)
        hi = np.minimum(xB_hi, n - 1)
        inside_tot += int(np.maximum(hi - lo + 1, 0).sum())
        # not outside: fB(x, iy) < 0  and fmix(ia+1, x+1, iy+1) > 0
        S0 = iy ** (M - 1) + (n - iy) ** (M - 1)
        R0 = (n - iy) ** (M - 1)
        xB2 = (n * R0 - 1) // S0                            # largest x with x S0 < n R0
        Q1 = g * (ia + 1) + (G - g) * (iy + 1)
        Sp1 = Q1 ** (M - 1) + (D - Q1) ** (M - 1)
        Rp1 = (D - Q1) ** (M - 1)
        Q0min1 = (D * Rp1) // Sp1 + 1
        xm2 = _cdiv(Q0min1 - g * (ia + 1), G - g) - 1      # smallest x with Q0(ia+1, x+1) >= Q0min1
        lo2 = np.maximum(xm2, 0)
        hi2 = np.minimum(xB2, n - 1)
        notout_tot += int(np.maximum(hi2 - lo2 + 1, 0).sum())
    return Fr(inside_tot, n ** 3), Fr(notout_tot, n ** 3)


def _thr_le(alpha, beta, n):
    """largest integer X with alpha + beta*X <= 0 (beta >= 0), clipped to [-1, n+1]."""
    out = np.full(alpha.shape, n + 1, dtype=np.int64)
    pos = beta > 0
    out[pos] = np.floor_divide(-alpha[pos], beta[pos])
    out[~pos & (alpha > 0)] = -1
    return np.clip(out, -1, n + 1)


def columns_any_gamma(depth, W=16, S=8):
    n = 1 << depth
    iy = np.arange(n, dtype=np.int64)
    inside_tot = 0
    notout_tot = 0
    for ia in range(n // 2):
        Y = iy + 1
        Sx = Y * Y + (n - Y) ** 2
        R = (n - Y) ** 2
        xB_hi = (n * R - 1) // Sx - 1
        # inside: exists k with fmix_k(ia, x, iy) > 0 ; smallest x over k
        D = W * n
        xm = np.full(n, n + 5, dtype=np.int64)
        for k in range(1, W):
            Q = k * ia + (W - k) * iy
            Sp = Q * Q + (D - Q) ** 2
            Rp = (D - Q) ** 2
            Q0min = (D * Rp) // Sp + 1
            xm = np.minimum(xm, _cdiv(Q0min - k * ia, W - k))
        lo = np.maximum(xm, 0)
        hi = np.minimum(xB_hi, n - 1)
        inside_tot += int(np.maximum(hi - lo + 1, 0).sum())
        # outside-by-Bernstein: every coefficient b(x1) = alpha + beta*x1 <= 0 at the top corner
        a1 = ia + 1
        y1 = iy + 1
        E = S * n
        T = np.full(n, n + 1, dtype=np.int64)
        for j in range(S):
            def coeffs(x1):
                u1 = (S - j) * x1 + j * a1
                v1 = (S - j - 1) * x1 + (j + 1) * a1
                u = (S - j) * y1 + j * a1
                v = (S - j - 1) * y1 + (j + 1) * a1
                U1, V1, Uu, Vv = E - u1, E - v1, E - u, E - v
                return [3 * (u1 * u * u - U1 * Uu * Uu),
                        (v1 * u * u + 2 * u1 * u * v) - (V1 * Uu * Uu + 2 * U1 * Uu * Vv),
                        (u1 * v * v + 2 * v1 * u * v) - (U1 * Vv * Vv + 2 * V1 * Uu * Vv),
                        3 * (v1 * v * v - V1 * Vv * Vv)]
            c0 = coeffs(np.zeros(n, np.int64))
            c1 = coeffs(np.ones(n, np.int64))
            for b0, b1 in zip(c0, c1):
                beta = b1 - b0
                assert (beta >= 0).all()
                T = np.minimum(T, _thr_le(b0, beta, n))
        # not outside: fB(x, iy) < 0 and x1 = x+1 > T
        S0 = iy * iy + (n - iy) ** 2
        R0 = (n - iy) ** 2
        xB2 = (n * R0 - 1) // S0
        lo2 = np.maximum(T, 0)          # x+1 > T  <=>  x >= T
        hi2 = np.minimum(xB2, n - 1)
        notout_tot += int(np.maximum(hi2 - lo2 + 1, 0).sum())
    return Fr(inside_tot, n ** 3), Fr(notout_tot, n ** 3)


def spot_check_cells(M, depth, k=400, seed=1):
    """Brute-force Fraction classification of random cells vs the column formulas' logic."""
    rng = random.Random(seed)
    n = 1 << depth
    def fB(x, y):
        return x * y ** (M - 1) - (1 - x) * (1 - y) ** (M - 1)
    def fm(a, x, y):
        return fB((a + x) / 2, (a + y) / 2)
    agree = 0
    for _ in range(k):
        # sample near the region: pick a point inside by rejection on a coarse random search
        while True:
            a, x, y = rng.randrange(n // 2), rng.randrange(n), rng.randrange(n)
            A0, X0, Y0 = Fr(a, n), Fr(x, n), Fr(y, n)
            if fB(X0, Y0) < Fr(1, 50) and fm(A0, X0, Y0) > -Fr(1, 50):
                break
        A1, X1, Y1 = Fr(a + 1, n), Fr(x + 1, n), Fr(y + 1, n)
        ins = fB(X1, Y1) < 0 and fm(A0, X0, Y0) > 0
        out = fB(X0, Y0) >= 0 or fm(A1, X1, Y1) <= 0
        # dense Fraction samples inside the cell must respect the classification
        good = True
        for _s in range(6):
            P = (A0 + Fr(rng.random()) / n, X0 + Fr(rng.random()) / n, Y0 + Fr(rng.random()) / n)
            inreg = P[0] < Fr(1, 2) and fB(P[1], P[2]) < 0 and fm(*P) > 0
            if ins and not inreg:
                good = False
            if out and inreg:
                good = False
        agree += good
    return agree == k


def check_volumes():
    d = load("volumes.json")
    ok = True
    msgs = []
    for name, M in (("M3_gamma_half", 3), ("M4_gamma_half", 4), ("M5_gamma_half", 5)):
        it = d[name]
        lo, up = columns_gamma_half(M, it["depth"])
        ok &= lo == F(it["lower"]) and up == F(it["upper"])
        msgs.append(f"M={M}: [{float(lo):.5e}, {float(up):.5e}]")
    it = d["M3_any_gamma"]
    lo, up = columns_any_gamma(it["depth"])
    ok &= lo == F(it["lower"]) and up == F(it["upper"])
    msgs.append(f"M=3 any gamma: [{float(lo):.4e}, {float(up):.4e}]")
    ok &= spot_check_cells(3, 8)
    order = F(d["M4_gamma_half"]["lower"]) > F(d["M3_gamma_half"]["upper"]) > F(d["M3_gamma_half"]["lower"]) > F(d["M5_gamma_half"]["upper"])
    ok &= order
    ok &= F(d["M3_any_gamma"]["lower"]) > F(d["M3_gamma_half"]["upper"])
    msgs.append(f"V4 > V3 > V5: {order}")
    return bool(ok), "; ".join(msgs)


def check_mc():
    from . import mc
    pre = load("prereg.json")
    saved = load("mc.json")
    res = mc.run(pre)
    same = all(abs(res[k]["mean"] - saved["results"][k]["mean"]) < 1e-12 for k in res)
    # exact drifts from the checker's own formulas
    eps = Fr(1, 200)
    a, p1, p2 = _family_coins(eps)
    gs = Fr(mc.GAMMA_STAR).limit_denominator(10**6)
    ex = {"A": 2 * a - 1, "B": tree_drift([p1, p2, p2])[0],
          "mix_1/2": tree_drift([(a + p1) / 2, (a + p2) / 2, (a + p2) / 2])[0],
          "mix_gamma*": tree_drift([gs * a + (1 - gs) * p for p in (p1, p2, p2)])[0]}
    for s in ("ABB", "AABB", "ABABB"):
        ex[s] = seq_drift(s, a, p1, p2)
    he = Fr(3, 1000)
    c = [Fr(9, 10) - he, Fr(1, 4) - he, Fr(1, 4) - he, Fr(7, 10) - he]
    ex["history_Bprime"] = history_drift(c)
    ex["history_mix_1/2"] = history_drift([(Fr(1, 2) - he + x) / 2 for x in c])
    ex = {k: float(v) for k, v in ex.items()}
    tests = mc.evaluate(res, ex)
    return bool(same and all(tests.values())), f"re-run identical: {same}; pre-registered tests {tests}"


# ------------------------------------------------------------------ open-loop optimality (Velleman-Wagon)
# Proof pattern (checked here, independently of parrondo.openloop):
#   h(pi) = max_j pi.c_j.  If for every action a and every j there are convex weights lam with
#   r_a + P_a c_j - g 1 <= sum_m lam_m c_m (componentwise), then pi.r_a + h(pi P_a) <= g + h(pi)
#   on the whole simplex, so every open-loop sequence has sum_{t<T} E[gain_t] <= T g + osc(h).
#   If moreover c_k = r_{s_k} + P_{s_k} c_{k+1} - g along the cycle s (indices mod L), then playing
#   s periodically has long-run gain exactly g (telescoping), so s is optimal.

def _ring_lin(c0, c1):
    """coins as linear polynomials in eps, lowest-first: w = c0 + c1*eps."""
    return [Fr(c0), Fr(c1)]


def _games_lin():
    a = _ring_lin(Fr(1, 2), -1)
    p1 = _ring_lin(Fr(1, 10), -1)
    p2 = _ring_lin(Fr(3, 4), -1)
    W = {"A": [a, a, a], "B": [p1, p2, p2]}
    one = [Fr(1)]
    P = {}
    r = {}
    for k, w in W.items():
        M = [[[Fr(0)] for _ in range(3)] for _ in range(3)]
        for i in range(3):
            M[i][(i + 1) % 3] = w[i]
            M[i][(i - 1) % 3] = _lp_add(one, _lp_scale(w[i], -1))
        P[k] = M
        r[k] = [_lp_add(_lp_scale(x, 2), [Fr(-1)]) for x in w]
    return P, r


def _lp_add(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]


def _lp_scale(a, s):
    return [x * s for x in a]


def _lp_mul(a, b):
    out = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return out


def _lp_trim(a):
    a = list(a)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def _lp_eval(a, x):
    s = Fr(0)
    for c in reversed(a):
        s = s * x + c
    return s


def _arb_sign_on(p, e0: Fr, e1: Fr, depth=0):
    """+1 / -1 if the polynomial p (lowest-first, Fractions) has constant nonzero sign on [e0, e1]
    (arb interval evaluation with bisection), 0 if this could not be certified."""
    from flint import arb, fmpq
    x = arb(fmpq(e0.numerator, e0.denominator)).union(arb(fmpq(e1.numerator, e1.denominator)))
    v = arb(0)
    for c in reversed(p):
        v = v * x + arb(fmpq(c.numerator, c.denominator))
    if v > 0:
        return 1
    if v < 0:
        return -1
    if depth > 40:
        return 0
    m = (e0 + e1) / 2
    s1 = _arb_sign_on(p, e0, m, depth + 1)
    s2 = _arb_sign_on(p, m, e1, depth + 1)
    return s1 if s1 == s2 and s1 != 0 else 0


def check_openloop_interval(it, P, r, seq, bound_only=False):
    from flint import ctx
    ctx.prec = 256
    e0, e1 = F(it["e0"]), F(it["e1"])
    Q = [F(x) for x in it["Q"]]
    g = [F(x) for x in it["g_num"]]
    C = [[[F(x) for x in comp] for comp in c] for c in it["C_num"]]
    sQ = _arb_sign_on(Q, e0, e1)
    if sQ == 0:
        return False, "denominator sign"
    def image(a, c):
        # numerator over Q of r_a + P_a c - g  ->  r_a*Q + P_a c_num - g_num
        out = []
        for i in range(3):
            v = _lp_mul(r[a][i], Q)
            for j in range(3):
                v = _lp_add(v, _lp_mul(P[a][i][j], c[j]))
            out.append(_lp_trim(_lp_add(v, _lp_scale(g, -1))))
        return out
    Ct = [[_lp_trim(comp) for comp in c] for c in C]
    seen = set()
    for row in it["rows"]:
        a, j = row["action"], row["c_index"]
        seen.add((a, j))
        v = image(a, C[j])
        if "equal_to" in row:
            if v != Ct[row["equal_to"]]:
                return False, f"equality row {a},{j}"
            continue
        lam = [F(x) for x in row["lam"]]
        if any(x < 0 for x in lam) or sum(lam) != 1 or len(lam) != len(C):
            return False, "lam not convex"
        for i in range(3):
            comb = [Fr(0)]
            for m, l in enumerate(lam):
                if l:
                    comb = _lp_add(comb, _lp_scale(C[m][i], l))
            d = _lp_trim(_lp_add(comb, _lp_scale(v[i], -1)))
            if d == [0]:
                continue
            if _arb_sign_on(d, e0, e1) != sQ:
                return False, f"row {a},{j} comp {i} on [{float(e0)}, {float(e1)}]"
    if seen != {(a, j) for a in "AB" for j in range(len(C))}:
        return False, "missing rows"
    if bound_only:
        return True, "ok (bound only)"
    # cycle relations: c_k = r_{s_k} + P_{s_k} c_{k+1} - g  ->  g is the gain of the periodic sequence
    idx = it["cycle_indices"]
    L = len(seq)
    for k in range(L):
        if image(seq[k], C[idx[(k + 1) % L]]) != Ct[idx[k]]:
            return False, f"cycle relation {k}"
    return True, "ok"


def check_openloop_point(cert):
    """Exact-rational certificate at a single eps."""
    eps = F(cert["eps"])
    a, p1, p2 = _family_coins(eps)
    W = {"A": [a, a, a], "B": [p1, p2, p2]}
    P = {k: ring_P(v) for k, v in W.items()}
    r = {k: [2 * x - 1 for x in v] for k, v in W.items()}
    g = F(cert["g_star"])
    C = [[F(x) for x in c] for c in cert["C"]]
    def image(act, c):
        return [r[act][i] + sum(P[act][i][j] * c[j] for j in range(3)) - g for i in range(3)]
    for row in cert["dominations"]:
        lam = [F(x) for x in row["lam"]]
        if any(x < 0 for x in lam) or sum(lam) != 1:
            return False
        v = image(row["action"], C[row["c_index"]])
        comb = [sum(lam[m] * C[m][i] for m in range(len(C))) for i in range(3)]
        if not all(v[i] <= comb[i] for i in range(3)):
            return False
    if {(row["action"], row["c_index"]) for row in cert["dominations"]} != {(x, j) for x in "AB" for j in range(len(C))}:
        return False
    # g is the ABABB drift (checker's own periodic solver)
    return g == seq_drift(cert["seq"], a, p1, p2)


def check_openloop():
    d = load("openloop.json")
    ok = True
    msgs = []
    for cert in d["certificates"]:
        o = check_openloop_point(cert)
        ok &= o
        msgs.append(f"eps={cert['eps']}: ABABB optimal, g*={float(F(cert['g_star'])):.7f}, |C|={len(cert['C'])}: {o}")
    dp = load("openloop_param.json")
    P, r = _games_lin()
    covered = []
    nint = 0
    for part in dp["parts"]:
        seq = part["seq"]
        for it in part["intervals"]:
            o, why = check_openloop_interval(it, P, r, seq)
            nint += 1
            if not o:
                ok = False
                msgs.append(f"FAIL {seq} {why}")
            covered.append((F(it["e0"]), F(it["e1"]), seq))
        # sanity: at one rational eps inside, g equals the exact periodic drift
        it = part["intervals"][0]
        em = (F(it["e0"]) + F(it["e1"])) / 2
        gm = _lp_eval([F(x) for x in it["g_num"]], em) / _lp_eval([F(x) for x in it["Q"]], em)
        ok &= gm == seq_drift(seq, *_family_coins(em))
    # the crossover: ABABB beats ABABABB at GAP_LO and loses to it at GAP_HI (exact drifts)
    glo, ghi = F(dp["gap"]["range"][0]), F(dp["gap"]["range"][1])
    cross = (seq_drift("ABABB", *_family_coins(glo)) > seq_drift("ABABABB", *_family_coins(glo))
             and seq_drift("ABABB", *_family_coins(ghi)) < seq_drift("ABABABB", *_family_coins(ghi)))
    ok &= cross
    # the gap: bound-only certificate g <= g_num/Q, and that bound is negative on the gap
    gi = dp["gap"]["interval"]
    o, why = check_openloop_interval(gi, P, r, "ABABB", bound_only=True)
    neg = _arb_sign_on([F(x) for x in gi["g_num"]], glo, ghi) == -_arb_sign_on([F(x) for x in gi["Q"]], glo, ghi) != 0
    ok &= o and neg and F(gi["e0"]) == glo and F(gi["e1"]) == ghi
    msgs.append(f"crossover in ({float(glo):.10f}, {float(ghi):.10f}): {cross}; gap bound (g <= drift(ABABB)+1e-6 < 0): {o and neg}")
    # signs for the no-win corollary: on every ABABABB interval the optimum g = g_num/Q is negative
    # (exact polynomial sign checks); ABABB's sign on (0.0363944, GAP_LO] comes from eps_thresholds (Sturm).
    neg_all = True
    for part in dp["parts"]:
        if part["seq"] != "ABABABB":
            continue
        for it in part["intervals"]:
            e0, e1 = F(it["e0"]), F(it["e1"])
            sg = _arb_sign_on([F(x) for x in it["g_num"]], e0, e1)
            sq = _arb_sign_on([F(x) for x in it["Q"]], e0, e1)
            neg_all &= sg != 0 and sq != 0 and sg == -sq
    ok &= neg_all
    msgs.append(f"g_ABABABB < 0 on all of [{float(ghi):.10f}, 0.1]: {neg_all}")
    okc, dc = check_crossover()
    okg, dg = check_gap_identity()
    ok &= okc and okg
    msgs += [dc, dg]
    covered.sort()
    # contiguity of each part
    for part in dp["parts"]:
        ivs = sorted((F(it["e0"]), F(it["e1"])) for it in part["intervals"])
        ok &= ivs[0][0] == F(part["range"][0]) and ivs[-1][1] == F(part["range"][1])
        ok &= all(x[1] == y[0] for x, y in zip(ivs, ivs[1:]))
        msgs.append(f"{part['seq']} optimal on [{float(F(part['range'][0])):.12g}, {float(F(part['range'][1])):.12g}] ({len(ivs)} intervals)")
    return bool(ok), "; ".join(msgs)


def check_m2_periodic():
    """M = 2: random mixtures can never be paradoxical, but periodic play can (parity locking).
    a = 49/100, p1 = 1/20, p2 = 9/10: A and B lose, AB started from even capital wins."""
    a, p1, p2 = Fr(49, 100), Fr(1, 20), Fr(9, 10)
    W = {"A": [a, a], "B": [p1, p2]}
    P = {k: ring_P(v) for k, v in W.items()}
    def run(seq, start, periods=1):
        v = [Fr(int(i == start)) for i in range(2)]
        tot = Fr(0)
        for _ in range(periods):
            for s in seq:
                tot += sum(v[i] * (2 * W[s][i] - 1) for i in range(2))
                v = [sum(v[i] * P[s][i][j] for i in range(2)) for j in range(2)]
        return tot / (len(seq) * periods), v
    dA = 2 * a - 1
    dB_even, _ = run("B", 0, 2)        # parity alternates, so B's average over 2 steps from any start
    dB_odd, _ = run("B", 1, 2)
    dAB_even, v_end = run("AB", 0)
    dAB_odd, _ = run("AB", 1)
    ok = (dA == Fr(-1, 50) and dB_even == dB_odd == Fr(-1, 20) and v_end == [1, 0]
          and dAB_even == Fr(39, 100) and dAB_odd == Fr(-23, 50))
    return ok, f"M=2 periodic counterexample a=0.49,p1=0.05,p2=0.9: A {float(dA):+.2f}, B {float(dB_even):+.2f}, AB from even {float(dAB_even):+.2f}, from odd {float(dAB_odd):+.2f}"


def check_ethier_lee_gamma():
    """D(gamma) at eps = 0 equals Ethier-Lee (2009) mu_C(0) at rho = 1/3, and is odd in h = gamma - 1."""
    import sympy as sp
    g, rho, h = sp.symbols("gamma rho h")
    a, p1, p2 = sp.Rational(1, 2), sp.Rational(1, 10), sp.Rational(3, 4)
    w = [g * a + (1 - g) * p for p in (p1, p2, p2)]
    l = [1 - x for x in w]
    pis = []
    for i in range(3):
        t = 0
        for k in range(3):
            term = 1
            for j in range(1, k + 1):
                term *= w[(i - j) % 3]
            for j in range(1, 3 - k):
                term *= l[(i + j) % 3]
            t += term
        pis.append(t)
    D = 3 * (sp.prod(w) - sp.prod(l)) / sum(pis)
    el = 3 * g * (1 - g) * (2 - g) * (1 - rho) ** 3 * (1 + rho) / (
        8 * (1 + rho + rho ** 2) ** 2 + g * (2 - g) * (1 - rho) ** 2 * (1 + 4 * rho + rho ** 2))
    ok1 = sp.simplify(D - el.subs(rho, sp.Rational(1, 3))) == 0
    ok2 = sp.simplify(D - 12 * g * (1 - g) * (2 - g) / (169 + 22 * g - 11 * g ** 2)) == 0
    Dh = sp.simplify(D.subs(g, h + 1))
    ok3 = sp.simplify(Dh + Dh.subs(h, -h)) == 0
    return bool(ok1 and ok2 and ok3)


def _volume_scipy(M):
    """Independent (non-rigorous) cross-check of V_M: different variable order (p2 innermost,
    using the explicit inverse Y(x) = 1/(1 + (x/(1-x))^(1/(M-1)))), scipy adaptive quadrature with
    the kinks located by brentq and passed as breakpoints."""
    import numpy as np
    from scipy.integrate import quad
    from scipy.optimize import brentq
    n = M - 1
    def Y(x):
        return 1.0 / (1.0 + (x / (1.0 - x)) ** (1.0 / n)) if 0 < x < 1 else (1.0 if x <= 0 else 0.0)
    def kinks(x):
        pts = []
        for f in (lambda a: 2 * Y((a + x) / 2) - a - Y(x), lambda a: 2 * Y((a + x) / 2) - a):
            if f(0) * f(0.5) < 0:
                pts.append(brentq(f, 0, 0.5, xtol=1e-16))
        return sorted(pts)
    def inner(x):
        f = lambda a: max(0.0, Y(x) - max(0.0, 2 * Y((a + x) / 2) - a))
        pts = [0.0] + kinks(x) + [0.5]
        return sum(quad(f, u, v, epsabs=1e-16, epsrel=1e-14, limit=200)[0] for u, v in zip(pts, pts[1:]))
    xs = np.linspace(1e-9, 1 - 1e-9, 2001)
    cnt = [len(kinks(x)) for x in xs]
    br = [0.0] + [0.5 * (xs[i] + xs[i + 1]) for i in range(len(xs) - 1) if cnt[i] != cnt[i + 1]] + [1.0]
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return sum(quad(inner, u, v, epsabs=1e-16, epsrel=1e-13, limit=400)[0] for u, v in zip(br, br[1:]))


def check_volumes_arb():
    """Arb-certified V_M, M = 3..10: (1) re-run the ball quadrature and require overlap with the
    stored balls, (2) independent scipy quadrature in another variable order agrees to 1e-10
    relative, (3) the balls lie inside the exact box brackets of check_volumes (M = 3, 4, 5),
    (4) the shape V_3 < V_4 > V_5 > ... > V_10 holds for the balls (rigorous comparisons)."""
    from flint import arb, ctx
    from . import arbvol
    d = load("volumes_arb.json")["volumes"]
    ctx.prec = 128
    balls = {int(M): arb(v["ball"]) for M, v in d.items()}
    ok = sorted(balls) == list(range(3, 11))
    rerun_ok = True
    for M in sorted(balls):
        V, _, _ = arbvol.volume(M)
        ctx.prec = 128
        rerun_ok &= bool(V.overlaps(balls[M])) and float(balls[M].rad()) < 1e-15
    sc_ok = all(abs(_volume_scipy(M) - float(balls[M].mid())) < 1e-10 * float(balls[M].mid()) for M in sorted(balls))
    box = load("volumes.json")
    box_ok = True
    for M in (3, 4, 5):
        it = box[f"M{M}_gamma_half"]
        lo, hi = F(it["lower"]), F(it["upper"])
        box_ok &= bool(balls[M] > arb(lo.numerator) / lo.denominator) and bool(balls[M] < arb(hi.numerator) / hi.denominator)
    shape = bool(balls[3] < balls[4]) and all(bool(balls[M] > balls[M + 1]) for M in range(4, 10))
    ok &= rerun_ok and sc_ok and box_ok and shape
    vals = ", ".join(f"V{M}={float(balls[M].mid()):.12e}" for M in sorted(balls))
    return bool(ok), (f"{vals}; radius < 1e-18; re-run overlaps: {rerun_ok}; independent quadrature agrees to 1e-10: {sc_ok}; "
                      f"inside box brackets: {box_ok}; V3 < V4 > V5 > ... > V10: {shape}")


def _identity_points(fun, num_lf, den_lf, deg_bound, start=Fr(1, 10**4)):
    """Check fun(e) = k * num(e)/den(e) (k a constant, fixed by the first point) at deg_bound + 2
    distinct rational points in (0, 1/10).  Proves the identity when deg_bound bounds the degree of
    fun_num*den - k*num*fun_den (see the degree bounds of Lemma 2)."""
    ks = set()
    n = deg_bound + 2
    for t in range(n):
        e = start + Fr(t, 1000 * n + 7)
        dn = _lp_eval(num_lf, e)
        ks.add(fun(e) * _lp_eval(den_lf, e) / dn if dn != 0 else None)
    return len(ks) == 1 and None not in ks


def check_crossover():
    """g_ABABB - g_ABABABB = k N/D with the stored degree-24 N, D (identity at degree-bound points);
    N has exactly one root in [0, 1/10] with a sign change, D has none (own Sturm sequences)."""
    d = load("crossover.json")
    N = [F(x) for x in d["poly_lowest_first"]]
    D = [F(x) for x in d["den_lowest_first"]]
    # drift of a word of length L: numerator deg <= 3L, denominator deg <= 2L (Lemma 2).  Difference of
    # L=5 and L=7 words: numerator deg <= max(15+14, 21+10) = 31, denominator deg <= 24.
    bound = max(31 + len(D) - 1, len(N) - 1 + 24)
    diff = lambda e: seq_drift("ABABB", *_family_coins(e)) - seq_drift("ABABABB", *_family_coins(e))
    ident = _identity_points(diff, N, D, bound)
    hf = lambda p: list(reversed(p))
    n_roots = sturm_count(hf(N), Fr(0), Fr(1, 10)) + (1 if N[0] == 0 else 0)
    d_roots = sturm_count(hf(D), Fr(0), Fr(1, 10)) + (1 if D[0] == 0 else 0)
    change = _lp_eval(N, Fr(0)) * _lp_eval(N, Fr(1, 10)) < 0
    glo, ghi = Fr(936067181, 10**10), Fr(936067182, 10**10)
    inside = _lp_eval(N, glo) * _lp_eval(N, ghi) < 0
    ok = ident and n_roots == 1 and d_roots == 0 and change and inside
    return ok, (f"crossover: identity at {bound + 2} points {ident}; numerator (deg {len(N) - 1}) has {n_roots} root in [0,1/10] "
                f"with a sign change {change}, inside the gap {inside}; denominator roots {d_roots}")


def check_gap_identity():
    """The gap bound g_num/Q equals g_ABABB + delta exactly (rational-function identity)."""
    dp = load("openloop_param.json")
    gi = dp["gap"]["interval"]
    delta = F(dp["gap"]["delta"])
    gn = [F(x) for x in gi["g_num"]]
    Q = [F(x) for x in gi["Q"]]
    num = _lp_add(gn, _lp_scale(Q, -delta))           # (g - delta) * Q
    # drift(ABABB) = N/Dt, deg N <= 15, deg Dt <= 10: N*Q - k*num*Dt has degree <= max(15+deg Q, deg num + 10)
    bound = max(15 + len(Q) - 1, len(num) - 1 + 10)
    ok = _identity_points(lambda e: seq_drift("ABABB", *_family_coins(e)), num, Q, bound)
    # and the constant k must be 1: compare at one point
    e = Fr(936067181, 10**10)
    ok &= _lp_eval(num, e) / _lp_eval(Q, e) == seq_drift("ABABB", *_family_coins(e))
    return ok, f"gap bound = g_ABABB + {delta} exactly: {ok}"
