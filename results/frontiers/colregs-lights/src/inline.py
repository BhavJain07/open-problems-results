#!/usr/bin/env python3
"""Masthead lights 'in a line' (Rule 14(b)) and parallax of separated lights.

Geometry (exact, horizontal plane): forward masthead light F at the origin, after masthead
light A at distance s directly astern of F.  Observer O at distance R (metres) from F, at
relative bearing theta (deg) from the target's bow.  The horizontal angle alpha subtended at O
by F and A satisfies (law of sines; Lean COLREGs.Masthead.cross_identity)

    sin(alpha) = s |sin theta| / sqrt(R^2 + s^2 + 2 R s cos theta).

The lights appear 'in a line' iff alpha <= eps (stated assumption: eps is the eye's angular
resolution for two point lights).  Two values of eps are used:
  * 1 arcminute (textbook photopic acuity);
  * eps_reg = 1.28 m / 1852 m = 2.376 arcmin, the separation at which, per the Inland Annex
    Note to 33 CFR 84.15(b)(ii), two all-round lights 'will appear as one light to the naked eye'
    at one nautical mile.  (We use sin(eps) = 1.28/1852 exactly.)
Solving s^2 (1 - c^2) = sigma^2 (R^2 + s^2 + 2 R s c) for c = cos theta gives the half-width
theta*(R, s, sigma) of the 'in a line' cone:  c* = (-sigma^2 R + sqrt(sigma^4 R^2 - sigma^2 (R^2+s^2) + s^2)) / s.
"""
import math, sys

NM = 1852.0
SIG_1MIN = math.sin(math.radians(1 / 60))
SIG_REG = 1.28 / 1852


def half_width(R, s, sig):
    disc = sig**4 * R**2 - sig**2 * (R**2 + s**2) + s**2
    if disc < 0:
        return 112.5
    c = (-sig**2 * R + math.sqrt(disc)) / s
    if c <= math.cos(math.radians(112.5)):
        return 112.5
    if c >= 1:
        return 0.0
    return math.degrees(math.acos(c))


def subtended(R, s, th):
    t = math.radians(th)
    return math.degrees(math.asin(s * abs(math.sin(t)) / math.sqrt(R * R + s * s + 2 * R * s * math.cos(t))))


SEPS = [
    ("Intl L=50 (s>=L/2=25)", 25), ("Intl L=100 (50)", 50), ("Intl L>=200 (cap 100)", 100),
    ("Inland L=50 (s>=L/4=12.5)", 12.5), ("Inland L=100 (25)", 25), ("Inland L>=200 (cap 50)", 50),
    ("Inland W.Rivers 50-60 m (10)", 10),
]
RANGES = [0.5, 1, 2, 3, 6]


def main(out):
    for label, sig in (("eps = 1 arcmin", SIG_1MIN), ("eps_reg = 1.28/1852 rad (2.376')", SIG_REG)):
        out.write(f"\n== 'In a line' half-width theta* (deg), {label} ==\n")
        out.write("separation".ljust(32) + "".join(f"R={r} nm".rjust(11) for r in RANGES) + "\n")
        for name, s in SEPS:
            out.write(name.ljust(32) + "".join(f"{half_width(r*NM, s, sig):11.3f}" for r in RANGES) + "\n")
    out.write("\nMax horizontal separation angle (arcmin) seen broadside (theta=90) at range R:\n")
    for name, s in SEPS:
        out.write(name.ljust(32) + "".join(f"{60*subtended(r*NM, s, 90):11.3f}" for r in RANGES) + "\n")

    out.write("\n== Parallax: dark gap dead ahead (both sidelights cut off) ==\n")
    out.write("Sidelights at +-B/2 athwartships; observer dead ahead at range R from the sidelights sees\n"
              "each sidelight at atan(B/(2R)) outside its own sector.  Neither is visible if that exceeds\n"
              "the toe-in cut-off c in [1,3] deg: R < (B/2)/tan(c).\n")
    for B in (10, 32.3, 49, 61.5):
        r1 = (B / 2) / math.tan(math.radians(1)); r3 = (B / 2) / math.tan(math.radians(3))
        out.write(f"B={B} m: gap guaranteed (c=3) for R < {r3:7.1f} m = {r3/NM:.3f} nm; possible (c=1) for R < {r1:7.1f} m = {r1/NM:.3f} nm\n")

    out.write("\n== Parallax at the aft boundary: sidelight l metres forward of the sternlight ==\n")
    out.write("Observer at range R from the sternlight at its bearing 112.5; bearing from the sidelight:\n")
    for l in (30, 100, 250):
        row = []
        for Rn in (0.25, 0.5, 1, 2):
            R = Rn * NM
            t = math.radians(112.5)
            x, y = R * math.sin(t), R * math.cos(t)  # relative to sternlight, y forward
            thF = math.degrees(math.atan2(x, y - l))
            row.append(f"R={Rn}nm: +{thF-112.5:.2f}")
        out.write(f"l={l} m: " + ", ".join(row) + "  (deg; > 10 => dark gap for every compliant lantern)\n")


if __name__ == "__main__":
    main(sys.stdout)
