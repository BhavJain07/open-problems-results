#!/usr/bin/env python3
"""Intensity/range layer: Annex I s.8 visibility model + s.9(a)(ii) edge allowances.

Annex I s.8(a): I = 3.43e6 * T * D^2 * K^-D, T = 2e-7 lux, K = 0.8.  We read it, as the Annex
does, as the visibility criterion: a light of intensity I (cd) is visible at D nautical miles iff
I >= Ireq(D) = 0.686 * D^2 * (5/4)^D.  Ireq is strictly increasing in D > 0.

Exact rationals are used wherever D is an integer; ranges R(I) (inverse of Ireq) are computed
by bisection with 60-digit Decimal arithmetic (reported to 4 decimals, not machine-checked).
"""
from fractions import Fraction as F
from decimal import Decimal, getcontext
import sys

getcontext().prec = 60
C = F(686, 1000)   # 3.43e6 * 2e-7
K_INV = F(5, 4)    # 1/0.8


def ireq_exact(D):
    assert D.denominator == 1
    return C * D * D * K_INV ** D.numerator


def ireq_dec(D):
    D = Decimal(D)
    return Decimal("0.686") * D * D * (Decimal("1.25").ln() * D).exp()


def rng(I):
    lo, hi = Decimal(0), Decimal(30)
    I = Decimal(I.numerator) / Decimal(I.denominator) if isinstance(I, F) else Decimal(I)
    for _ in range(200):
        mid = (lo + hi) / 2
        if ireq_dec(mid) <= I:
            lo = mid
        else:
            hi = mid
    return lo


TABLE = {1: F(9, 10), 2: F(43, 10), 3: F(12), 4: F(27), 5: F(52), 6: F(94)}

# Rule 22 minimum ranges (nm) by length class (International = Inland for these lights)
CLASSES = {
    ">=50m": dict(mast=6, side=3, stern=3, allround=3),
    "20-50m": dict(mast=5, side=2, stern=2, allround=2),
    "12-20m": dict(mast=3, side=2, stern=2, allround=2),
    "<12m": dict(mast=2, side=1, stern=2, allround=2),
}


def main(out):
    out.write("== Annex I s.8 table vs formula (exact) ==\n")
    for D, I in TABLE.items():
        e = ireq_exact(F(D))
        out.write(f"D={D} nm: formula {float(e):.6f} cd (= {e}), table {float(I)} cd, "
                  f"{'table BELOW formula' if I < e else 'table >= formula'}; "
                  f"range of table value {float(rng(I)):.4f} nm\n")

    out.write("\n== Dangerous range window (overtaking observer sees sidelight, not sternlight) ==\n")
    out.write("Observer just beyond 112.5 deg (in the overtaking sector).  Compliant sternlight may be\n"
              "at 50% of its minimum at the sector edge; compliant sidelight may spill up to 5 deg\n"
              "beyond 112.5 decreasing steadily from its value at 112.5 (no maximum intensity).\n")
    for cls, r in CLASSES.items():
        Is = TABLE[r["stern"]]
        Ig = TABLE[r["side"]]
        lo = rng(Is / 2)
        hi_min = rng(Ig)
        out.write(f"{cls}: stern min {float(Is)} cd (edge 50% = {float(Is/2)} cd, visible to {float(lo):.4f} nm); "
                  f"sidelight min {float(Ig)} cd (visible to {float(hi_min):.4f} nm); ")
        if hi_min > lo:
            out.write(f"window with MINIMUM lights: ({float(lo):.4f}, {float(hi_min):.4f}) nm, width {float(hi_min-lo):.4f} nm\n")
        else:
            out.write("window with minimum lights: EMPTY; any sidelight brighter than "
                      f"{float(ireq_dec(lo)):.3f} cd opens a window beyond {float(lo):.4f} nm\n")

    out.write("\n== Explicit witness (exact rationals; Lean COLREGs.Intensity) ==\n")
    # vessel >= 50 m; sidelight core 13 cd (>= 12), linear spill to 0 at 117.5;
    # sternlight core 13 cd, linear 50% ramp 6.5 cd at 112.5 -> 13 cd at 117.5.
    th = F(1126, 10)
    side = F(13) * (F(2350, 20) - th) / 5
    stern = F(13, 2) * (1 + (th - F(225, 2)) / 5)
    req = ireq_exact(F(3))
    out.write(f"theta = {th} deg, D = 3 nm, Ireq = {req} = {float(req)} cd\n")
    out.write(f"sidelight spill = {side} = {float(side)} cd  visible: {side >= req}\n")
    out.write(f"sternlight      = {stern} = {float(stern)} cd  visible: {stern >= req}\n")
    # second witness: 12-50 m vessel at exactly D = 2 nm with table-minimum lights
    req2 = ireq_exact(F(2))
    th2 = F(225, 2) + F(1, 100)
    side2 = F(43, 10) * (F(235, 2) - th2) / 5
    stern2 = F(43, 20) * (1 + (th2 - F(225, 2)) / 5)
    out.write(f"12-50 m vessel, table-minimum 4.3 cd lights, D = 2 nm (its Rule 22 range), theta = {float(th2)}: "
              f"Ireq={float(req2)}, side={float(side2):.5f} vis={side2>=req2}, stern={float(stern2):.5f} vis={stern2>=req2}\n")
    # widest theta for that witness
    # side2(theta) >= req2 <=> theta <= 117.5 - 5*req2/4.3
    thmax = F(235, 2) - 5 * req2 / F(43, 10)
    out.write(f"   theta-window for that lantern at 2 nm: (112.5, {float(thmax):.6f}] = width {float(thmax-F(225,2)):.6f} deg\n")

    out.write("\n== Reverse direction (crossing observer sees sternlight, no sidelight) ==\n")
    for cls, r in CLASSES.items():
        Ig = TABLE[r["side"]]
        out.write(f"{cls}: sidelight at 50% edge ({float(Ig/2)} cd) invisible beyond {float(rng(Ig/2)):.4f} nm; "
                  f"conservative (observer assumes overtaking)\n")

    out.write("\n== Inland 84.01(c) 'practical cut-off' = 12.5% of minimum (vessels >= 20 m) ==\n")
    for cls, r in CLASSES.items():
        if cls in ("<12m", "12-20m"):
            continue
        Ig = TABLE[r["side"]]
        out.write(f"{cls}: sidelight at practical cut-off level {float(Ig/8)} cd still visible within {float(rng(Ig/8)):.4f} nm\n")


if __name__ == "__main__":
    main(sys.stdout)


def band_table(out):
    """Width of the unsafe theta-band beyond 112.5 for LINEAR profiles:
    sidelight I_G at 112.5 falling linearly to 0 at 117.5; sternlight at exactly 50% of its
    minimum I_S at 112.5 rising linearly to I_S at 117.5.  Unsafe at (theta, D) iff
    side(theta) >= Ireq(D) > stern(theta)."""
    out.write("\n== Unsafe theta-band width, linear profiles, vessel >= 50 m (I_S = 12 cd) ==\n")
    IS = Decimal(12)
    for IG in (12, 20, 50, 100):
        IG = Decimal(IG)
        row = []
        for D in ("2.3", "2.5", "2.75", "3.0", "3.5", "4.0"):
            r = ireq_dec(Decimal(D))
            # side >= r  <=>  x <= 5(1 - r/IG)   (x = theta - 112.5)
            xs = 5 * (1 - r / IG)
            # stern < r <=> IS/2 (1 + x/5) < r <=> x < 5(2r/IS - 1)
            xt = 5 * (2 * r / IS - 1)
            w = max(Decimal(0), min(xs, xt, Decimal(5)))
            row.append(f"D={D}: {float(w):.3f}")
        out.write(f"I_G = {IG} cd: " + ", ".join(row) + "\n")


if __name__ == "__main__":
    band_table(sys.stdout)
