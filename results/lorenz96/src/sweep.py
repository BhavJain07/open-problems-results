#!/usr/bin/env python3
"""Parameter sweep: cover [F0, F0 + n*w] (dir=+1) or [F0 - n*w, F0] (dir=-1) by n closed subintervals of width w.

For each subinterval [lo, hi] (exact decimal endpoints; consecutive subintervals share an endpoint string, so their
outward enclosures overlap) the h-sets are designed non-rigorously at the midpoint Fc (src/design4, with the centres
moving linearly in F), and then src/cover verifies everything rigorously for all F in [lo, hi].
The homoclinic orbit is continued from one subinterval to the next using the derivatives printed by design4.

usage: sweep.py F0 dir w n outdir tag  < guess(p1..p4 t [dp1..dp4 dt/dF] at F0)
Writes outdir/<tag>_<k>.in and outdir/<tag>_<k>.out and appends a summary line per subinterval to outdir/<tag>.log.
"""
import os, subprocess, sys
from decimal import Decimal, getcontext

getcontext().prec = 30
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(HERE, "design4")
COVER = os.path.join(HERE, "cover")
# chain geometry (see RESULT.md): N0 = box at p, N1..N9 = boxes at q0..q8 of the homoclinic orbit
GEOM = os.environ["SWEEP_GEOM"].split() if "SWEEP_GEOM" in os.environ else ["0", "8", "4e-5", "6e-5", "2.5e-5", "5e-5", "4", "1"]


def run_one(lo, hi, state, name, log, tag):
    """design at the midpoint of [lo, hi] and verify; returns (ok, new_state)."""
    p, t, dp, dtdF, Fprev = state
    Fc = (lo + hi) / 2
    dF = float(Fc) - Fprev
    guess = [p[i] + dp[i] * dF for i in range(4)] + [t + dtdF * dF, dtdF]
    d = subprocess.run(["nice", DESIGN, str(Fc), str(lo), str(hi)] + GEOM,
                       input=" ".join("%.17g" % x for x in guess), capture_output=True, text=True)
    nxt = [l for l in d.stderr.splitlines() if l.startswith("NEXT")]
    if d.returncode != 0 or not nxt:
        log.write("%s [%s, %s] DESIGN-FAIL %s\n" % (tag, lo, hi, d.stderr.strip().splitlines()[-1:]))
        log.flush()
        return False, state
    v = [float(x) for x in nxt[0].split()[1:]]
    new = (v[0:4], v[4], v[5:9], v[9], float(Fc))
    if os.environ.get("SWEEP_NOCOVER"):   # continuation only (no verification, no files)
        return True, new
    open(name + ".in", "w").write(d.stdout)
    c = subprocess.run(["nice", COVER], input=d.stdout, capture_output=True, text=True)
    open(name + ".out", "w").write(c.stdout)
    ok = c.returncode == 0 and "NOT ALL VERIFIED" not in c.stdout and "\nALL VERIFIED" in "\n" + c.stdout
    rt = [l for l in c.stdout.splitlines() if l.startswith("return time of G")]
    log.write("%s [%s, %s] %s %s\n" % (tag, lo, hi, "VERIFIED" if ok else "FAIL", rt[0] if rt else ""))
    log.flush()
    return ok, new


def main():
    F0 = Decimal(sys.argv[1]); dirn = int(sys.argv[2]); w = Decimal(sys.argv[3]); n = int(sys.argv[4])
    outdir = sys.argv[5]; tag = sys.argv[6]
    os.makedirs(outdir, exist_ok=True)
    g = [float(x) for x in sys.stdin.read().split()]
    dp, dtdF = (g[5:9], g[9]) if len(g) >= 10 else ([0.0] * 4, 0.0)
    state = (g[0:4], g[4], dp, dtdF, g[10] if len(g) >= 11 else float(F0))   # optional 11th number: F of the guess
    log = open(os.path.join(outdir, tag + ".log"), "a")
    for k in range(n):
        a = F0 + dirn * k * w
        b = F0 + dirn * (k + 1) * w
        lo, hi = (a, b) if dirn > 0 else (b, a)
        name = os.path.join(outdir, "%s_%04d" % (tag, k))
        ok, st = run_one(lo, hi, state, name, log, tag)
        if not ok:
            # fallback: the two halves, in the direction of the sweep
            if os.path.exists(name + ".in"):
                os.rename(name + ".in", name + "_failed.in"); os.rename(name + ".out", name + "_failed.out")
            m = (lo + hi) / 2
            halves = [(lo, m), (m, hi)] if dirn > 0 else [(m, hi), (lo, m)]
            st = state
            for h, (l2, h2) in enumerate(halves):
                ok, st = run_one(l2, h2, st, name + "_h%d" % h, log, tag)
                if not ok:
                    break
            if not ok:
                break
        state = st
        # continuation state at the last midpoint (p, t, dp/dF, dt/dF, F), for restarting the sweep
        open(os.path.join(outdir, tag + ".state"), "w").write(" ".join("%.17g" % x for x in st[0] + [st[1]] + st[2] + [st[3], st[4]]) + "\n")


if __name__ == "__main__":
    main()
