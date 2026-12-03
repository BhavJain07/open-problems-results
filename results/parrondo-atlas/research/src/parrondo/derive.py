"""Finder: derive every result and save certificates to research/certs/.

    uv run python -m parrondo.derive          (about 1 minute, 1 thread)

The checker (parrondo.check) re-verifies the saved certificates with separate code.
"""
from __future__ import annotations

import itertools
import json
import time
from fractions import Fraction as Fr
from functools import partial
from pathlib import Path

import sympy as sp

from . import games as G
from . import volume as V

ROOT = Path(__file__).resolve().parents[2]
CERTS = ROOT / "certs"

e, g = sp.symbols("epsilon gamma")


def fs(x: Fr) -> str:
    return f"{x.numerator}/{x.denominator}"


def iso(poly: sp.Poly, lo, hi, width=Fr(1, 10**30)):
    """Isolating intervals (exact rationals) of the real roots of poly inside (lo, hi)."""
    out = []
    for (a, b), _m in poly.intervals(eps=sp.Rational(width.numerator, width.denominator)):
        if a >= lo and b <= hi:
            out.append((Fr(int(a.p), int(a.q)), Fr(int(b.p), int(b.q))))
    return out


def poly_coeffs(p: sp.Poly) -> list[str]:
    """Integer coefficients, highest degree first (after clearing denominators)."""
    _, p = p.clear_denoms()
    p = p.primitive()[1]
    return [str(int(c)) for c in p.all_coeffs()]


# ------------------------------------------------------------------ 1. baseline
def baseline():
    out = {"source": "Harmer & Abbott 1999 (Nature 402:864; Stat. Sci. 14:206)", "cases": {}}
    for label, eps in (("eps_0.005", Fr(1, 200)), ("eps_0", Fr(0))):
        c = G.classic(eps)
        a, p1, p2 = c["a"], c["p1"], c["p2"]
        row = {"eps": fs(eps)}
        dA, _ = G.ring_drift(G.coins_A(a, 3))
        dB, piB = G.ring_drift(G.coins_B(p1, p2, 3))
        dM, piM = G.ring_drift(G.coins_mix(a, p1, p2, 3, Fr(1, 2)))
        row["A"] = {"drift": fs(dA)}
        row["B"] = {"drift": fs(dB), "pi": [fs(x) for x in piB]}
        row["mix_1/2"] = {"drift": fs(dM), "pi": [fs(x) for x in piM], "p_win": fs((1 + dM) / 2)}
        for s in ("AB", "AAB", "ABB", "AABB", "ABABB"):
            d, _ = G.periodic_drift(s, a, p1, p2, 3)
            row[s] = {"drift": fs(d)}
        out["cases"][label] = row
    out["literature"] = {
        "pi0_B_eps0": "5/13", "pi0_mix_eps0": "245/709", "p_win_mix_eps0": "727/1418",
        "pi0_B_eps0.005_lab": "0.3836 (lab/fottengill-process, 38.36%)",
        "winning_sequences": "ABB, AABB win and A, B lose (Harmer & Abbott 1999 Fig. 3)",
    }
    # history-dependent game, Parrondo-Harmer-Abbott 2000 (eps = 0.003)
    h = G.classic_history(Fr(3, 1000))
    dBp, piBp = G.history_drift(h["c"])
    q = [Fr(1, 2) * h["a"] + Fr(1, 2) * x for x in h["c"]]
    dHm, _ = G.history_drift(q)
    h0 = G.classic_history(Fr(0))
    out["history"] = {"source": "Parrondo, Harmer & Abbott 2000 (PRL 85:5226)", "eps": "3/1000",
                      "Bprime_drift": fs(dBp), "mix_1/2_drift": fs(dHm),
                      "Bprime_drift_eps0": fs(G.history_drift(h0["c"])[0])}
    return out


# ------------------------------------------------------------------ 2. ring-current identity
def ring_identity(Ms=range(2, 11)):
    res = []
    for M in Ms:
        w = sp.symbols(f"w0:{M}", positive=True)
        l = sp.symbols(f"l0:{M}", positive=True)
        # Markov-chain-tree (spanning trees rooted at i) weights, written out directly:
        # pi_i ~ sum_{k=0}^{M-1} prod_{j=1}^{k} w_{i-j} * prod_{j=1}^{M-1-k} l_{i+j}
        pis = []
        for i in range(M):
            t = 0
            for k in range(M):
                term = 1
                for j in range(1, k + 1):
                    term *= w[(i - j) % M]
                for j in range(1, M - k):
                    term *= l[(i + j) % M]
                t += term
            pis.append(sp.expand(t))
        Z = sp.expand(sum(pis))
        res.append({"M": M, "pi_unnormalised": [str(p) for p in pis], "Z": str(Z),
                    "claim": "drift = M*(prod w - prod l)/Z when w_i + l_i = 1"})
    return res


# ------------------------------------------------------------------ 3. eps thresholds
def eps_thresholds():
    """Along the classic family a=1/2-e, p1=1/10-e, p2=3/4-e (0<e<1/10)."""
    c = {k: G.sym(v) for k, v in G.classic(Fr(0)).items() if k != "M"}
    a, p1, p2 = c["a"] - e, c["p1"] - e, c["p2"] - e
    out = {"family": "a=1/2-e, p1=1/10-e, p2=3/4-e, M=3, domain 0<e<1/10", "items": []}
    # B sign polynomial
    fB = sp.Poly(sp.expand(G.ring_sign_poly([p1, p2, p2])), e)
    out["fB_poly"] = poly_coeffs(fB)
    # mixtures gamma=1/2 and general gamma
    q0, q = g * a + (1 - g) * p1, g * a + (1 - g) * p2
    F = sp.expand(G.ring_sign_poly([q0, q, q]))
    out["F_mix_gamma"] = str(F)
    items = []
    fh = sp.Poly(F.subs(g, sp.Rational(1, 2)), e)
    r = iso(fh, 0, sp.Rational(1, 10))
    items.append({"name": "random 50/50 mixture", "poly": poly_coeffs(fh), "roots": [[fs(x), fs(y)] for x, y in r],
                  "monotone_decreasing_in_eps": True})
    for s in ("AAB", "ABB", "AABB", "ABABB", "AB"):
        d, _ = G.periodic_drift(s, a, p1, p2, 3)
        num, den = sp.fraction(sp.factor(sp.together(d)))
        pn = sp.Poly(sp.expand(num), e)
        pd = sp.Poly(sp.expand(den), e)
        r = iso(pn, 0, sp.Rational(1, 10))
        rd = iso(pd, 0, sp.Rational(1, 10))
        items.append({"name": s, "poly": poly_coeffs(pn), "den": poly_coeffs(pd),
                      "roots": [[fs(x), fs(y)] for x, y in r], "den_roots": len(rd),
                      "sign_at_0.005": int(sp.sign(d.subs(e, sp.Rational(1, 200))))})
    out["items"] = items
    # best gamma for eps tolerance: maximise e*(gamma) => F = 0, dF/dgamma = 0
    Fe = sp.Poly(F, g, e)
    R = sp.Poly(sp.resultant(F, sp.diff(F, g), g), e)
    roots = iso(R, 0, sp.Rational(1, 10))
    best = None
    for lo_, hi_ in roots:
        em = (lo_ + hi_) / 2
        # gamma at this eps: double root of F(em, gamma)
        Fg = sp.Poly(F.subs(e, G.sym(em)), g)
        gr = [complex(z) for z in Fg.nroots(n=30)]
        cands = [z.real for z in gr if abs(z.imag) < 1e-6 and 0 < z.real < 1]
        if cands:
            best = (lo_, hi_, cands)
    lo_, hi_, cands = best
    gstar = sum(cands) / len(cands)
    # witnesses: at eps slightly below lo the mixture with a rational gamma wins; above hi no gamma wins
    gw = Fr(round(gstar * 10**12), 10**12)
    elo = lo_ - Fr(1, 10**12)
    ehi = hi_ + Fr(1, 10**12)
    out["eps_max_any_gamma"] = {
        "resultant_poly": poly_coeffs(R), "root": [fs(lo_), fs(hi_)], "gamma_star_approx": gstar,
        "witness": {"eps": fs(elo), "gamma": fs(gw)}, "no_gamma_at_eps": fs(ehi),
    }
    return out


# ------------------------------------------------------------------ 4. optimal gamma
def optimal_gamma():
    res = {}
    for label, eps in (("eps_0.005", Fr(1, 200)), ("eps_0", Fr(0))):
        c = G.classic(eps)
        a, p1, p2 = (G.sym(c[k]) for k in ("a", "p1", "p2"))
        w = [g * a + (1 - g) * p for p in (p1, p2, p2)]
        d, _ = G.ring_drift(w)
        d = sp.factor(sp.together(d))
        num, den = sp.fraction(d)
        dd = sp.factor(sp.together(sp.diff(d, g)))
        dn, _ = sp.fraction(dd)
        P = sp.Poly(sp.expand(dn), g)
        facs = sp.factor_list(P)[1]
        found = []
        for fpoly, _m in facs:
            fp = sp.Poly(fpoly, g)
            for lo_, hi_ in iso(fp, 0, 1):
                found.append((fp, lo_, hi_))
        # the maximiser: largest drift among critical points
        best = max(found, key=lambda t: float(d.subs(g, G.sym((t[1] + t[2]) / 2))))
        fp, lo_, hi_ = best
        mid = (lo_ + hi_) / 2
        res[label] = {
            "drift_num": str(sp.expand(num)), "drift_den": str(sp.expand(den)),
            "factor_poly": poly_coeffs(fp), "root": [fs(lo_), fs(hi_)],
            "gamma_star_float": float(mid), "drift_at_star_float": float(d.subs(g, G.sym(mid))),
            "drift_at_half": fs(Fr(str(d.subs(g, sp.Rational(1, 2))))),
        }
    return res


# ------------------------------------------------------------------ 5. fair + fair => mixture wins (z3)
def z3_fair_mix(Ms=range(3, 9)):
    import z3
    out = []
    for M in Ms:
        for side in ("p1<1/2 => mix wins", "p1>1/2 => mix loses"):
            p1, p2, gg = z3.Reals("p1 p2 g")
            s = z3.Solver()
            q0 = gg / 2 + (1 - gg) * p1
            q = gg / 2 + (1 - gg) * p2
            s.add(0 < p1, p1 < 1, 0 < p2, p2 < 1, 0 < gg, gg < 1)
            s.add(p1 * p2 ** (M - 1) == (1 - p1) * (1 - p2) ** (M - 1))
            fm = q0 * q ** (M - 1) - (1 - q0) * (1 - q) ** (M - 1)
            if side.startswith("p1<"):
                s.add(p1 < z3.RealVal(1) / 2, fm <= 0)
            else:
                s.add(p1 > z3.RealVal(1) / 2, fm >= 0)
            t = time.time()
            r = str(s.check())
            smt = s.to_smt2()
            fn = CERTS / f"z3_fairmix_M{M}_{'win' if side.startswith('p1<') else 'lose'}.smt2"
            fn.write_text(smt)
            out.append({"M": M, "statement": side, "negation_result": r, "file": fn.name,
                        "seconds": round(time.time() - t, 3)})
    return out


# ------------------------------------------------------------------ 6. periodic sequences
def primitive_necklaces(Lmax):
    for L in range(1, Lmax + 1):
        for bits in itertools.product("AB", repeat=L):
            s = "".join(bits)
            if s != min(s[i:] + s[:i] for i in range(L)):
                continue
            if any(L % d == 0 and s == s[:d] * (L // d) for d in range(1, L)):
                continue
            yield s


def periodic_search(Lmax=12):
    res = {}
    for label, eps in (("eps_0.005", Fr(1, 200)), ("eps_0", Fr(0))):
        c = G.classic(eps)
        fl = [float(c[k]) for k in ("a", "p1", "p2")]
        scored = sorted(((G.periodic_drift(s, *fl, 3)[0], s) for s in primitive_necklaces(Lmax)), reverse=True)
        top = scored[:10]
        exact_top = []
        for _, s in top[:5]:
            d, _ = G.periodic_drift(s, c["a"], c["p1"], c["p2"], 3)
            exact_top.append({"seq": s, "drift": fs(d)})
        res[label] = {"Lmax": Lmax, "n_sequences": len(scored), "top": exact_top,
                      "winning_fraction": sum(1 for d, _ in scored if d > 0) / len(scored)}
    return res


# ------------------------------------------------------------------ 7. volumes
def volumes():
    out = {}
    runs = [
        ("M3_gamma_half", partial(V.classify_ring, M=3, gnum=1, gden=2), 3, 14),
        ("M4_gamma_half", partial(V.classify_ring, M=4, gnum=1, gden=2), 3, 13),
        ("M5_gamma_half", partial(V.classify_ring, M=5, gnum=1, gden=2), 3, 11),
        ("M3_any_gamma", V.classify_ring_anygamma, 3, 12),
    ]
    for name, cl, dim, depth in runs:
        t = time.time()
        r = V.octree(cl, dim, depth)
        out[name] = {"lower": fs(r["lower"]), "upper": fs(r["upper"]), "depth": depth,
                     "levels": r["levels"], "lower_float": float(r["lower"]),
                     "upper_float": float(r["upper"]), "seconds": round(time.time() - t, 1)}
        print(name, float(r["lower"]), float(r["upper"]), flush=True)
    out["domain"] = "(a, p1, p2) in [0,1/2] x [0,1] x [0,1] (A loses <=> a < 1/2); volumes are absolute"
    out["losing_pairs_volume"] = "1/4"
    return out


def main():
    CERTS.mkdir(exist_ok=True)
    t0 = time.time()
    steps = [("baseline.json", baseline), ("ring_identity.json", ring_identity),
             ("eps_thresholds.json", eps_thresholds), ("optimal_gamma.json", optimal_gamma),
             ("z3_fairmix.json", z3_fair_mix), ("periodic.json", periodic_search),
             ("volumes.json", volumes)]
    for fn, f in steps:
        t = time.time()
        data = f()
        (CERTS / fn).write_text(json.dumps(data, indent=1, default=str))
        print(f"{fn}: {time.time() - t:.1f}s", flush=True)
    # new in the revision: rigorous volumes (Arb) and open-loop optimality certificates
    from . import arbvol, openloop
    arbvol.main()
    openloop.main()
    print(f"total {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
