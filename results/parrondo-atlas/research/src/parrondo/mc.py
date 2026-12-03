"""Monte Carlo cross-check (MEASURED). Pre-registration is written before any simulation.

    uv run python -m parrondo.mc --prereg   # writes certs/prereg.json (refuses to overwrite)
    uv run python -m parrondo.mc            # runs the pre-registered experiment -> certs/mc.json
"""
from __future__ import annotations

import json
import math
import sys
import time
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np

from . import games as G

CERTS = Path(__file__).resolve().parents[2] / "certs"

PREREG = {
    "written": "before any simulation was run",
    "seed": 20261128,
    "players": 10000,
    "burn_in": 400,
    "steps": 4000,
    "estimator": "mean over players of (capital gain over the measured steps / steps); "
                 "players are independent, so the CI is mean +/- z * sd/sqrt(players)",
    "confidence": "99.9% per strategy (z = 3.2905), i.e. family-wise >= 99.1% over 9 strategies (Bonferroni)",
    "tests": [
        "T1: every interval contains the exact drift computed by verify (all 9)",
        "T2: the intervals for A, B (capital) and B' (history) lie entirely below 0",
        "T3: the intervals for mix 1/2, mix gamma*, ABB, AABB, ABABB and the history mix lie entirely above 0",
    ],
    "strategies": ["A", "B", "mix_1/2", "mix_gamma*", "ABB", "AABB", "ABABB", "history_Bprime", "history_mix_1/2"],
    "parameters": "capital games: eps = 1/200 (Harmer-Abbott); history games: eps = 3/1000 (PHA 2000); "
                  "gamma* = 0.40816 (rounded drift-maximising mixing probability)",
}
Z = 3.2905
GAMMA_STAR = 0.40816


def exact_drifts() -> dict:
    c = G.classic(Fr(1, 200))
    a, p1, p2 = c["a"], c["p1"], c["p2"]
    out = {
        "A": G.ring_drift(G.coins_A(a, 3))[0],
        "B": G.ring_drift(G.coins_B(p1, p2, 3))[0],
        "mix_1/2": G.ring_drift(G.coins_mix(a, p1, p2, 3, Fr(1, 2)))[0],
        "mix_gamma*": G.ring_drift(G.coins_mix(a, p1, p2, 3, Fr(GAMMA_STAR).limit_denominator(10**6)))[0],
    }
    for s in ("ABB", "AABB", "ABABB"):
        out[s] = G.periodic_drift(s, a, p1, p2, 3)[0]
    h = G.classic_history(Fr(3, 1000))
    out["history_Bprime"] = G.history_drift(h["c"])[0]
    out["history_mix_1/2"] = G.history_drift([Fr(1, 2) * h["a"] + Fr(1, 2) * x for x in h["c"]])[0]
    return {k: float(v) for k, v in out.items()}


def _simulate_capital(rng, n, T0, T, chooser, a, p1, p2):
    X = np.zeros(n, np.int64)
    gain = np.zeros(n, np.int64)
    for t in range(T0 + T):
        game = chooser(t, n, rng)  # bool array: True = A
        pw = np.where(game, a, np.where(X % 3 == 0, p1, p2))
        step = np.where(rng.random(n) < pw, 1, -1)
        X += step
        if t >= T0:
            gain += step
    return gain / T


def _simulate_history(rng, n, T0, T, gamma, a, c):
    state = rng.integers(0, 4, n)
    gain = np.zeros(n, np.int64)
    c = np.array(c)
    for t in range(T0 + T):
        pw = c[state]
        if gamma > 0:
            useA = rng.random(n) < gamma
            pw = np.where(useA, a, pw)
        win = rng.random(n) < pw
        state = 2 * (state & 1) + win
        if t >= T0:
            gain += np.where(win, 1, -1)
    return gain / T


def run(prereg: dict) -> dict:
    rng = np.random.default_rng(prereg["seed"])
    n, T0, T = prereg["players"], prereg["burn_in"], prereg["steps"]
    a, p1, p2 = 0.5 - 0.005, 0.1 - 0.005, 0.75 - 0.005
    def periodic(seq):
        return lambda t, n, rng: np.full(n, seq[t % len(seq)] == "A")
    def rand(gm):
        return lambda t, n, rng: rng.random(n) < gm
    choosers = {"A": periodic("A"), "B": periodic("B"), "mix_1/2": rand(0.5), "mix_gamma*": rand(GAMMA_STAR),
                "ABB": periodic("ABB"), "AABB": periodic("AABB"), "ABABB": periodic("ABABB")}
    res = {}
    for name in prereg["strategies"]:
        t = time.time()
        if name in choosers:
            g = _simulate_capital(rng, n, T0, T, choosers[name], a, p1, p2)
        else:
            ah = 0.5 - 0.003
            ch = [0.9 - 0.003, 0.25 - 0.003, 0.25 - 0.003, 0.7 - 0.003]
            g = _simulate_history(rng, n, T0, T, 0.5 if "mix" in name else 0.0, ah, ch)
        m, sd = float(g.mean()), float(g.std(ddof=1))
        hw = Z * sd / math.sqrt(n)
        res[name] = {"mean": m, "ci": [m - hw, m + hw], "sd_player": sd, "seconds": round(time.time() - t, 2)}
    return res


def evaluate(res: dict, exact: dict) -> dict:
    t1 = all(res[k]["ci"][0] <= exact[k] <= res[k]["ci"][1] for k in res)
    t2 = all(res[k]["ci"][1] < 0 for k in ("A", "B", "history_Bprime"))
    t3 = all(res[k]["ci"][0] > 0 for k in ("mix_1/2", "mix_gamma*", "ABB", "AABB", "ABABB", "history_mix_1/2"))
    return {"T1": t1, "T2": t2, "T3": t3}


def main():
    CERTS.mkdir(exist_ok=True)
    pf = CERTS / "prereg.json"
    if "--prereg" in sys.argv:
        if pf.exists():
            print("prereg.json already exists; not overwriting")
            return
        pf.write_text(json.dumps(PREREG, indent=1))
        print("wrote", pf)
        return
    prereg = json.loads(pf.read_text())
    res = run(prereg)
    exact = exact_drifts()
    out = {"results": res, "exact": exact, "tests": evaluate(res, exact)}
    (CERTS / "mc.json").write_text(json.dumps(out, indent=1))
    for k, v in res.items():
        print(f"{k:18s} {v['mean']:+.5f}  CI [{v['ci'][0]:+.5f}, {v['ci'][1]:+.5f}]  exact {exact[k]:+.5f}")
    print(out["tests"])


if __name__ == "__main__":
    main()
