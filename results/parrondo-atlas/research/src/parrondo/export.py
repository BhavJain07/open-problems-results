"""Write the site data: ../site/public/data/results.json   (uv run python -m parrondo.export)"""
from __future__ import annotations

import json
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np

from . import games as G

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT.parent / "site" / "public" / "data"


def f(s):
    return float(Fr(s))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    C = lambda n: json.loads((ROOT / "certs" / n).read_text())
    base, eps, og, per, vol, mc = (C(x) for x in ("baseline.json", "eps_thresholds.json", "optimal_gamma.json",
                                                  "periodic.json", "volumes.json", "mc.json"))
    claims = json.loads((ROOT / "claims.json").read_text())
    b5, b0 = base["cases"]["eps_0.005"], base["cases"]["eps_0"]
    baseline = {
        "eps": 0.005,
        "rows": [
            {"what": "Game A, average gain per game", "ours": f(b5["A"]["drift"]), "exact": b5["A"]["drift"], "lit": "-0.010 (A: 1/2 - eps)"},
            {"what": "Game B, average gain per game", "ours": f(b5["B"]["drift"]), "exact": b5["B"]["drift"], "lit": "loses (Harmer & Abbott 1999)"},
            {"what": "Game B, time spent on multiples of 3", "ours": f(b5["B"]["pi"][0]), "exact": b5["B"]["pi"][0], "lit": "38.36% (lab instrument)"},
            {"what": "50/50 random mix, gain per game", "ours": f(b5["mix_1/2"]["drift"]), "exact": b5["mix_1/2"]["drift"], "lit": "wins (Harmer & Abbott 1999)"},
            {"what": "AABB, gain per game", "ours": f(b5["AABB"]["drift"]), "exact": b5["AABB"]["drift"], "lit": "wins (Harmer & Abbott 1999, Fig. 3)"},
            {"what": "ABB, gain per game", "ours": f(b5["ABB"]["drift"]), "exact": b5["ABB"]["drift"], "lit": "wins"},
            {"what": "eps=0: B on multiples of 3", "ours": f(b0["B"]["pi"][0]), "exact": b0["B"]["pi"][0], "lit": "5/13"},
            {"what": "eps=0: mix on multiples of 3", "ours": f(b0["mix_1/2"]["pi"][0]), "exact": b0["mix_1/2"]["pi"][0], "lit": "245/709"},
            {"what": "eps=0: mix, chance of winning a game", "ours": f(b0["mix_1/2"]["p_win"]), "exact": b0["mix_1/2"]["p_win"], "lit": "727/1418"},
            {"what": "History game B' (eps=0.003), gain", "ours": f(base["history"]["Bprime_drift"]), "exact": base["history"]["Bprime_drift"], "lit": "loses (PHA 2000)"},
            {"what": "History 50/50 mix (eps=0.003), gain", "ours": f(base["history"]["mix_1/2_drift"]), "exact": base["history"]["mix_1/2_drift"], "lit": "wins (PHA 2000)"},
        ],
    }
    thresholds = []
    for it in eps["items"]:
        r = it["roots"][-1]
        thresholds.append({"name": it["name"], "eps_star": None if it["name"] == "AB" else f(r[0]),
                           "poly": it["poly"]})
    em = eps["eps_max_any_gamma"]
    thresholds.append({"name": "best random mix (any gamma)", "eps_star": f(em["root"][0]), "gamma": em["gamma_star_approx"]})
    # eps*(gamma) curve and drift(gamma) curves, from the exact formulas (floats, for drawing)
    gs = np.linspace(0.0, 1.0, 201)
    def fmix(e, g):
        a, p1, p2 = 0.5 - e, 0.1 - e, 0.75 - e
        q0, q = g * a + (1 - g) * p1, g * a + (1 - g) * p2
        return q0 * q * q - (1 - q0) * (1 - q) ** 2
    epsc = []
    for g in gs[1:-1]:
        lo, hi = 0.0, 0.1
        if fmix(1e-12, g) <= 0:
            epsc.append(0.0)
            continue
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if fmix(mid, g) > 0 else (lo, mid)
        epsc.append(lo)
    def drift(e, g):
        a, p1, p2 = 0.5 - e, 0.1 - e, 0.75 - e
        w = [g * a + (1 - g) * p for p in (p1, p2, p2)]
        return float(G.ring_drift([Fr(x) for x in w])[0])
    curves = {"gamma": [round(x, 4) for x in gs.tolist()],
              "eps_star": [0.0] + [round(x, 7) for x in epsc] + [0.0],
              "drift_eps0": [round(drift(0.0, g), 6) for g in gs],
              "drift_eps005": [round(drift(0.005, g), 6) for g in gs]}
    optimal = {k: {"gamma": v["gamma_star_float"], "drift": v["drift_at_star_float"], "poly": v["factor_poly"],
                   "drift_half": f(v["drift_at_half"])} for k, v in og.items()}
    periodic = {}
    for k, v in per.items():
        periodic[k] = {"n": v["n_sequences"], "winning_fraction": v["winning_fraction"],
                       "top": [{"seq": t["seq"], "drift": f(t["drift"])} for t in v["top"]]}
    volumes = {k: {"lower": v["lower_float"], "upper": v["upper_float"], "depth": v["depth"]} for k, v in vol.items() if isinstance(v, dict)}
    va = C("volumes_arb.json")["volumes"]
    volumes_arb = {k: {"mid": v["mid"], "rad": v["rad"]} for k, v in va.items()}
    ol = C("openloop.json")
    olp = C("openloop_param.json")
    openloop = {"g_star": {c["eps"]: f(c["g_star"]) for c in ol["certificates"]},
                "ranges": [{"seq": p["seq"], "lo": f(p["range"][0]), "hi": f(p["range"][1]), "n": len(p["intervals"])} for p in olp["parts"]],
                "crossover": C("crossover.json")["eps_x"]}
    data = {"volumes_arb": volumes_arb, "openloop": openloop, "baseline": baseline, "thresholds": thresholds, "curves": curves, "optimal_gamma": optimal,
            "periodic": periodic, "volumes": volumes, "mc": mc, "claims": claims}
    (OUT / "results.json").write_text(json.dumps(data, separators=(",", ":")))
    print("wrote", OUT / "results.json", (OUT / "results.json").stat().st_size, "bytes")


if __name__ == "__main__":
    main()
