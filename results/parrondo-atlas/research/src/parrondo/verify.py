"""Re-verify every claim from the saved certificates.

    cd research && uv run python -m parrondo.verify

Prints PASS/FAIL per claim and writes research/claims.json.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from . import check as C

ROOT = Path(__file__).resolve().parents[2]
CMD = "cd research && uv run python -m parrondo.verify"

CLAIMS = [
    ("baseline_harmer_abbott", "PROVED", "certs/baseline.json", C.check_baseline,
     "Reproduction. Exact rational drifts of the Harmer-Abbott games (eps=1/200, M=3): A = -1/100, B = -73443/8446300 (-0.008695), "
     "50/50 random mix = +223/14200 (+0.015704); ABB, AABB, ABABB win. At eps=0 the stationary laws are 5/13 (B) and 245/709 (mix) "
     "with win probability 727/1418, as published. History game (PHA 2000, eps=3/1000): B' = -2/301, 50/50 mix = +4/693."),
    ("ring_current_region", "PROVED", "certs/ring_identity.json", C.check_ring_identity,
     "Classical (Harmer-Abbott-Taylor 2000; Pyke 2003, eq. 4.9). For a capital-dependent game with modulus M and coins w_i in (0,1), the "
     "probability current across every edge equals prod w - prod l (telescoping proof, all M), so the drift is M(prod w - prod l)/Z with Z a "
     "positive polynomial; machine-checked symbolically for M=2..10. Hence, for B with coin p1 at residue 0 and p2 elsewhere, the paradox region "
     "of the gamma-mixture is {a<1/2} & {f_M(p1,p2) < 0} & {f_M(q0,q) > 0}, f_M(x,y) = x y^(M-1) - (1-x)(1-y)^(M-1), q_i = gamma a + (1-gamma) p_i."),
    ("eps_thresholds", "PROVED", "certs/eps_thresholds.json", None,
     "On the Harmer-Abbott family (a=1/2-e, p1=1/10-e, p2=3/4-e) A and B lose for every e in (0,1/10); the 50/50 mix wins iff "
     "e < 0.0131093 (unique real root of 320e^3-16e^2+229e-3, the numerator of Pyke's exact drift (2003, eqs. 5.11-5.12)); periodic AAB, AABB, "
     "ABB, ABABB win iff e < 0.0092925, 0.0124076, 0.0326764, 0.0363944 (Sturm-certified algebraic numbers; drift identities checked at "
     "degree-bound + 2 points); strict alternation AB loses for every e>0; the best random mixture (gamma ~ 0.3967) wins iff "
     "e < sqrt((37 sqrt(185) - 503)/1352) = 0.0137176 (root of 114244e^4+85007e^2-16)."),
    ("optimal_gamma", "PROVED", "certs/optimal_gamma.json", C.check_optimal_gamma,
     "Corollary of the Ethier-Lee (2009) closed form for the mixture drift: at e=0, D(gamma) = 12 gamma(1-gamma)(2-gamma)/(169+22gamma-11gamma^2), "
     "odd in h = gamma-1, so D' is a biquadratic in h and the maximiser is gamma* = 1 - sqrt(11638 - 286 sqrt(1609))/22 = 0.4145883 "
     "(max drift 0.026201 vs 18/709 = 0.025388 at gamma=1/2); at e=1/200, gamma* = 0.4081615 (max drift 0.016641)."),
    ("fair_plus_fair_wins", "PROVED", "certs/z3_fairmix.json", C.check_z3,
     "Known (Pyke 2003, Thm 4.1, in greater generality; restated by Ethier-Lee 2009, Thm 2). If A is fair (a=1/2) and B is fair with p1 < 1/2, "
     "every random mixture (0<gamma<1) strictly wins, for every M >= 3; if p1 > 1/2 every mixture strictly loses. We give an alternative "
     "short proof (strict subadditivity of z -> artanh(t tanh z)) and SMT verifications (z3 unsat) for M=3..8. For M=2 random mixtures "
     "are never paradoxical (the mixture drift is a convex combination)."),
    ("periodic_optimum", "CERTIFIED", "certs/periodic.json", C.check_periodic,
     "Exact-arithmetic confirmation of the Velleman-Wagon (2000/01) search: among all 747 primitive periodic patterns of length <= 12, "
     "ABABB has the largest drift, both at e=1/200 (+0.065247) and at e=0 (+3613392/47747645). 707 of the 747 patterns win at e=1/200."),
    ("openloop_optimum", "CERTIFIED", "certs/openloop.json + certs/openloop_param.json", C.check_openloop,
     "First rigorous proof (exact certificate) of Dinis's (2008) numerical finding that ABABB is the best open-loop sequence, extended in e. "
     "For the Harmer-Abbott games (e = amount subtracted from every coin's win probability) with e in [0, 0.0936067181] (including Dinis's e=0 and Velleman-Wagon's e=0.005), no infinite open-loop strategy (any sequence S_1, S_2, ... of "
     "A/B chosen in advance, deterministic or randomised independently of the outcomes, any initial capital) has long-run expected gain "
     "per game larger than ABABB's: for the capital process, E[X_T - X_0] <= T g_ABABB(e) + K(e) for all T (K = osc h), so limsup E[X_T - X_0]/T <= g_ABABB, attained by ABABB. "
     "ABABB wins only for e < 0.0363944; on (0.0363944, 0.0936067181] it is the least-losing open-loop strategy. ABABB ceases to be optimal beyond the crossover "
     "e_x = 0.09360671814 (unique root in [0,1/10] of a degree-24 polynomial; Sturm-checked, denominator root-free); ABABABB is the certified "
     "optimum on [0.0936067182, 1/10]. Exact average-reward Bellman certificates on the belief simplex (h = max of 7-19 linear functions), "
     "parametric in e on 72 intervals; the 1e-10 gap carries the bound g <= g_ABABB + 1e-6 (identity checked exactly). "
     "Corollary (from optimality on [0,1/10], g_ABABB < 0 on (0.0363944, e_x] and g_ABABABB < 0 on [e_x, 1/10], all sign-checked): for e > 0.0363944 no open-loop strategy wins. "
     "The e = 1/200 case is formalised in Lean 4 (decide +kernel; axioms propext, Classical.choice, Quot.sound)."),
    ("region_volume", "CERTIFIED", "certs/volumes_arb.json", C.check_volumes_arb,
     "Volume of the paradox region in (a,p1,p2)-space for the 50/50 mixture, Arb ball quadrature (radius < 1e-18): "
     "V3 = 3.06155139901436e-4, V4 = 3.18507014898210e-4, V5 = 2.55515995326782e-4, V6 = 1.97579432269411e-4, V7 = 1.53889995404158e-4, "
     "V8 = 1.21957744698349e-4, V9 = 9.8466163744683e-5, V10 = 8.0891600553105e-5; V2 = 0. So V3 < V4 > V5 > ... > V10: the volume is not "
     "monotone in M, it peaks at M = 4 among 2..10. For M=3, 4*V3 = 0.12246% of the (A loses, B loses) triples."),
    ("region_volume_any_gamma", "CERTIFIED", "certs/volumes.json", C.check_volumes,
     "Exact integer box subdivision (independent of the quadrature): V3 in [3.0457e-4, 3.0778e-4], V4 in [3.1474e-4, 3.2295e-4], V5 in "
     "[2.4210e-4, 2.7898e-4] (all containing the Arb values), and allowing any mixing probability gamma, M=3: V3_any in [5.584e-4, 8.456e-4] "
     "(a loose bracket)."),
    ("no_paradox_cases", "NEGATIVE", "certs/eps_thresholds.json + certs/z3_fairmix.json + certs/volumes_arb.json", None,
     "Where the paradox cannot happen: (i) modulus M=2 with random mixtures (any gamma): the mixture drift is a convex combination of A's and "
     "B's. This is false for periodic play: at M=2 parity alternates deterministically, and for a=0.49, p1=0.05, p2=0.9 A loses (-0.02) and B "
     "loses (-0.05) while AB started from even capital wins (+0.39 per game); (ii) strict alternation ABAB... on the Harmer-Abbott family: "
     "exactly fair at e=0 and losing for every e in (0,1/10); (iii) rarity: for M=3 and a 50/50 mix, 0.12246% of the (A loses, B loses) "
     "volume is paradoxical."),
    ("monte_carlo", "MEASURED", "certs/mc.json", C.check_mc,
     "Pre-specified simulation (10,000 players x 4,000 games, seed fixed in prereg.json; the file was committed together with the results, "
     "so its priority is not independently verifiable): all 9 exact drifts lie inside the 99.9% confidence intervals; A, B, B' are "
     "significantly losing and all 6 combined strategies significantly winning."),
]


def main():
    out = []
    allok = True
    t_all = time.time()
    eps_detail = None
    for cid, status, cert, fn, stmt in CLAIMS:
        t = time.time()
        try:
            if cid == "eps_thresholds":
                ok, detail, _ = C.check_eps_thresholds()
            elif cid == "no_paradox_cases":
                ok1, _, res = C.check_eps_thresholds()
                ok2, d2 = C.check_z3()
                ok4, d4 = C.check_m2_periodic()
                from flint import arb
                v = arb(C.load("volumes_arb.json")["volumes"]["3"]["ball"]) * 4
                ok3 = bool(v > arb("0.0012246")) and bool(v < arb("0.0012247"))
                ok = ok1 and ok2 and ok3 and ok4 and "loses" in res["AB"]
                detail = f"M=2 random-mixture identity + z3: {ok2}; {d4}; AB: {res['AB']}; paradox share of losing pairs {float(v.mid()):.6%}"
            else:
                ok, detail = fn()
        except Exception as exc:  # a crash is a FAIL
            ok, detail = False, f"exception: {exc!r}"
        dt = time.time() - t
        allok &= ok
        print(f"{'PASS' if ok else 'FAIL'}  {cid:24s} [{status}]  {dt:6.1f}s  {detail}", flush=True)
        out.append({"id": cid, "statement": stmt, "status": status, "certificate_path": cert,
                    "checker": f"parrondo.check ({cid})", "runtime_s": round(dt, 2), "passed": bool(ok),
                    "detail": detail, "command": CMD})
    (ROOT / "claims.json").write_text(json.dumps(out, indent=1))
    print(f"{'ALL PASS' if allok else 'SOME FAILED'} in {time.time() - t_all:.1f}s")
    return allok


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
