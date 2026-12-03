"""Figures for the paper, from the saved certificates and exact formulas.

    cd research && uv run python ../paper/figures/make_figures.py
"""
import json
from fractions import Fraction as Fr
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from parrondo import games as G

HERE = Path(__file__).resolve().parent
CERTS = HERE.parents[1] / "research" / "certs"
C1, C2, C3, C4, C5, C6 = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#6250d6"
INK, MUTED = "#0b0b0b", "#52514e"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "font.family": "serif", "lines.linewidth": 1.6})


def fig_openloop():
    es = np.linspace(0, 0.1, 401)
    def per(s, e):
        return G.periodic_drift(s, 0.5 - e, 0.1 - e, 0.75 - e, 3)[0]
    def mix(e, g):
        return G.ring_drift(G.coins_mix(0.5 - e, 0.1 - e, 0.75 - e, 3, g))[0]
    gs = np.linspace(0.01, 0.99, 99)
    series = [("ABABB", [per("ABABB", e) for e in es], C1),
              ("ABABABB", [per("ABABABB", e) for e in es], C2),
              ("ABB", [per("ABB", e) for e in es], C3),
              ("best random mixture", [max(mix(e, g) for g in gs) for e in es], C4),
              ("B alone", [G.ring_drift(G.coins_B(0.1 - e, 0.75 - e, 3))[0] for e in es], MUTED)]
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.6), gridspec_kw={"width_ratios": [1.5, 1]})
    ax = axs[0]
    for name, ys, col in series:
        ax.plot(es, ys, color=col, label=name, ls="--" if name == "B alone" else "-")
    ax.axhline(0, color=MUTED, lw=0.6)
    ax.axvline(0.0363944, color=INK, lw=0.6, ls=":")
    ax.set_xlim(0, 0.1); ax.set_xlabel(r"house edge $\varepsilon$"); ax.set_ylabel("long-run gain per game")
    ax.legend(frameon=False, fontsize=7.5, loc="lower left")
    ex = json.loads((CERTS / "crossover.json").read_text())["eps_x"]
    ax = axs[1]
    diff = (np.array(series[0][1]) - np.array(series[1][1])) * 1e3
    ax.plot(es, diff, color=C1)
    ax.axhline(0, color=MUTED, lw=0.6)
    ax.axvline(ex, color=INK, lw=0.6, ls=":")
    ax.annotate(r"$\varepsilon_\times=0.0936067\ldots$", (ex, 0), xytext=(0.05, 2.0), fontsize=8, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
    ax.set_xlim(0, 0.1); ax.set_xlabel(r"house edge $\varepsilon$")
    ax.set_ylabel(r"ABABB $-$ ABABABB ($\times10^{-3}$)")
    fig.tight_layout()
    fig.savefig(HERE / "fig_openloop.pdf")


def fig_volume():
    d = json.loads((CERTS / "volumes_arb.json").read_text())["volumes"]
    Ms = [2] + sorted(int(k) for k in d)
    V = [0.0] + [d[str(M)]["mid"] for M in Ms[1:]]
    fig, ax = plt.subplots(figsize=(3.3, 2.3))
    ax.plot(Ms, np.array(V) * 1e4, color=C1, marker="o", ms=5, mec="white", mew=1.2)
    for M, v in zip(Ms, V):
        if M in (3, 4, 10):
            off = (5, -11) if M == 3 else (5, 3)
            ax.annotate(f"{v*1e4:.4f}", (M, v * 1e4), xytext=off, textcoords="offset points", fontsize=7.5, color=INK)
    ax.set_xlabel("modulus $M$")
    ax.set_ylabel(r"$V_M\;(\times10^{-4})$")
    ax.set_xticks(Ms)
    fig.tight_layout()
    fig.savefig(HERE / "fig_volume.pdf")


def fig_simplex():
    cert = json.loads((CERTS / "openloop.json").read_text())["certificates"][0]   # eps = 1/200
    Cv = np.array([[float(Fr(x)) for x in c] for c in cert["C"]])
    # barycentric -> plane
    V = np.array([[0, 0], [1, 0], [0.5, np.sqrt(3) / 2]])
    n = 500
    xs, ys, lab = [], [], []
    for i in range(n + 1):
        for j in range(n + 1 - i):
            p = np.array([i, j, n - i - j]) / n
            xs.append(p @ V[:, 0]); ys.append(p @ V[:, 1]); lab.append(int(np.argmax(Cv @ p)))
    cols = [C1, C2, C3, C4, C5, C6, "#008300"]
    fig, ax = plt.subplots(figsize=(3.4, 3.0))
    ax.scatter(xs, ys, c=[cols[k] for k in lab], s=0.6, marker="s", linewidths=0, alpha=0.45, rasterized=True)
    # ABABB orbit (stationary beliefs at the start of each phase)
    eps = Fr(1, 200)
    c = G.classic(eps)
    W = {"A": G.coins_A(c["a"], 3), "B": G.coins_B(c["p1"], c["p2"], 3)}
    P = {k: G.ring_matrix(v) for k, v in W.items()}
    seq = "ABABB"
    Pc = P[seq[0]]
    for s in seq[1:]:
        Pc = G.matmul(Pc, P[s])
    pi = G.solve_stationary(Pc)
    pts = []
    for s in seq:
        pts.append(np.array([float(x) for x in pi]) @ V)
        pi = G.vecmat(pi, P[s])
    pts.append(pts[0])
    pts = np.array(pts)
    ax.plot(pts[:, 0], pts[:, 1], color=INK, lw=0.9, marker="o", ms=4, mfc="white")
    for k, (x, y) in enumerate(pts[:-1]):
        ax.annotate(f"{k}", (x, y), xytext=(4, -9), textcoords="offset points", fontsize=7)
    ax.plot([0, 1, 0.5, 0], [0, 0, np.sqrt(3) / 2, 0], color=MUTED, lw=0.8)
    for lbl, (x, y), off in zip(["0 mod 3", "1 mod 3", "2 mod 3"], V, [(-18, -11), (-14, -11), (-16, 5)]):
        ax.annotate(lbl, (x, y), xytext=off, textcoords="offset points", fontsize=7.5, color=MUTED)
    ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    fig.savefig(HERE / "fig_simplex.pdf", dpi=300)


if __name__ == "__main__":
    fig_openloop(); fig_volume(); fig_simplex()
    print("figures written")
