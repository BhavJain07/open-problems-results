#!/usr/bin/env python3
"""Exact binary-visibility model of COLREGs Part C / Annex I horizontal sectors.

Angles are exact rationals (fractions.Fraction) in degrees.  theta is the relative bearing
of the OBSERVER as seen from the TARGET, measured from the target's bow, clockwise
(starboard positive), theta in (-180, 180].

A compliant lantern is a choice of tolerance parameters (Annex I s.9(a), 84.15(a)):
  sidelight forward cut-off   c in [1, 3]   (visible iff theta > -c, for green)
  sidelight aft cut-off       a in [0, 5]   (visible iff theta <= 112.5 or theta < 112.5 + a)
  sternlight spill            b in [0, 5]   (visible iff |theta| >= 112.5 or |theta| > 112.5 - b)
  masthead spill              m in [0, 5]   (visible iff |theta| <= 112.5 or |theta| < 112.5 + m)
  all-round light             always visible (International all-round lights may have one
                              blind sector of up to 6 degrees, Annex I 9(b)(i); treated in
                              a separate remark)
  special flashing light      edge e in [90, 112.5]  (Inland Rule 21(g), no spill tolerance)

Parameters of different lights are independent, so the set of patterns possible at theta
is the product over lights of {forced} or {on, off}.  Each light has status DEF / MAYBE / OFF.
"""
from fractions import Fraction as F
from itertools import product
import json, sys

H = F(225, 2)          # 112.5
SIDE_FWD = (F(1), F(3))
SPILL = F(5)
SF_EDGE = (F(90), H)

DEF, MAYBE, OFF = "DEF", "MAYBE", "OFF"


def status_green(t):
    # forward edge (theta near 0): visible iff t > -c, c in [1,3]
    # aft edge: visible iff t <= H or t < H + a, a in [0,5]
    fwd = DEF if t > -SIDE_FWD[0] else (MAYBE if t > -SIDE_FWD[1] else OFF)
    aft = DEF if t <= H else (MAYBE if t < H + SPILL else OFF)
    if fwd == OFF or aft == OFF:
        return OFF
    if fwd == DEF and aft == DEF:
        return DEF
    return MAYBE


def status_red(t):
    return status_green(-t)


def status_stern(t):
    u = abs(t)
    return DEF if u >= H else (MAYBE if u > H - SPILL else OFF)


def status_mast(t):
    u = abs(t)
    return DEF if u <= H else (MAYBE if u < H + SPILL else OFF)


def status_allround(t):
    return DEF


def status_sf(t):
    u = abs(t)
    return DEF if u <= SF_EDGE[0] else (MAYBE if u <= SF_EDGE[1] else OFF)


LIGHTS = {
    "M": status_mast, "M2": status_mast, "G": status_green, "R": status_red,
    "S": status_stern, "W": status_allround, "SF": status_sf,
    "Y": status_stern,  # towing light(s): sternlight characteristics (Rule 21(d))
}

CONFIGS = {
    # International & Inland Rule 23(a), vessel >= 50 m (two masthead lights)
    "STD2": ["M", "M2", "G", "R", "S"],
    # Rule 23(a), vessel < 50 m with one masthead light
    "STD1": ["M", "G", "R", "S"],
    # International 23(d)(i) and Inland 23(d): < 12 m, all-round white + sidelights
    "AR12": ["W", "G", "R"],
    # International 23(d)(ii): < 7 m, <= 7 kn, all-round white, sidelights only "if practicable"
    "AR7": ["W"],
    # Inland 23(e): Great Lakes, all-round white in lieu of after masthead light AND sternlight
    "GL": ["M", "W", "G", "R"],
    # Inland 24(c)+(f)(i): pushing ahead (not composite): towboat masthead lights + two towing
    # lights (yellow, sternlight arc); barge forward end: sidelights + special flashing light
    "PUSH_INLAND": ["M", "M2", "G", "R", "Y", "SF"],
    # International 24(c): pushing ahead: masthead lights, sidelights, sternlight
    "PUSH_INTL": ["M", "M2", "G", "R", "S"],
}


def breakpoints():
    pts = {F(0), H, -H, H + SPILL, -(H + SPILL), H - SPILL, -(H - SPILL),
           SIDE_FWD[0], SIDE_FWD[1], -SIDE_FWD[0], -SIDE_FWD[1], F(180), F(-180),
           SF_EDGE[0], -SF_EDGE[0]}
    return sorted(pts)


def cells():
    """Partition (-180,180] into exact points and open intervals; return representative."""
    bp = breakpoints()
    out = []
    for i, p in enumerate(bp):
        if p != F(-180):
            out.append(("pt", p, p, p))
        if i + 1 < len(bp):
            q = bp[i + 1]
            out.append(("iv", p, q, (p + q) / 2))
    return out


def truth(t):
    """Rule situation for the observer O at relative bearing t from the target T, assuming a
    closing constant-bearing (collision) course and that T is forward of O's own beam+22.5
    (T is not overtaking O).  By the side lemma (Lean: COLREGs.Roles), O on T's starboard side
    iff T on O's port side."""
    if abs(t) > H:
        return "OVT"            # O overtaking T: O keeps out of the way (Rule 13)
    if t == 0:
        return "AHEAD"          # dead ahead: nominal Rule 14 (both nominal sidelights)
    if t > 0:
        return "CROSS_STBD"     # O on T's starboard side: T gives way, O stands on (Rule 15/17)
    return "CROSS_PORT"         # O on T's port side: O gives way


ROLE = {"OVT": "GIVE", "CROSS_STBD": "STAND", "CROSS_PORT": "GIVE", "AHEAD": "HEADON"}


def patterns(config, t):
    st = [(l, LIGHTS[l](t)) for l in config]
    forced = [l for l, s in st if s == DEF]
    free = [l for l, s in st if s == MAYBE]
    pats = []
    for bits in product([0, 1], repeat=len(free)):
        pats.append(frozenset(forced + [l for l, b in zip(free, bits) if b]))
    return st, pats


def naive_policy(P):
    """Pattern-only decision with the doubt clauses: any sternlight/towing light -> overtaking
    (13(b), and 13(c) if a sidelight is also seen); both sidelights -> head-on (14(b),(c));
    green only -> stand on; red only -> give way; white(s) only -> no aspect -> 13(c) doubt."""
    if "S" in P or "Y" in P:
        return "GIVE"
    if "G" in P and "R" in P:
        return "HEADON"
    if "G" in P:
        return "STAND"
    if "R" in P:
        return "GIVE"
    return "GIVE"


def classify(true_role, dec):
    if dec == true_role:
        return "ok"
    if true_role == "GIVE" and dec == "STAND":
        return "UNSAFE"           # opposite action; T (knowing it is overtaken) also stands on
    if true_role == "STAND" and dec == "GIVE":
        return "conservative"     # both vessels give way
    if "HEADON" in (true_role, dec):
        return "headon-variance"  # alter to starboard vs stand on / give way: compatible
    return "other"


def fmt(x):
    return str(float(x)) if x.denominator != 1 else str(x.numerator)


def analyse(name):
    cfg = CONFIGS[name]
    rows = []
    pat_index = {}
    for kind, lo, hi, rep in cells():
        st, pats = patterns(cfg, rep)
        tr = truth(rep)
        for P in pats:
            pat_index.setdefault(P, []).append((kind, lo, hi, tr))
        decs = sorted({(tuple(sorted(P)), naive_policy(P)) for P in pats})
        cls = sorted({classify(ROLE[tr], d) for _, d in decs})
        rows.append(dict(kind=kind, lo=lo, hi=hi, status=dict(st), truth=tr,
                         patterns=[(list(p), d) for p, d in decs], classes=cls))
    # minimal safe policy: GIVE if pattern can occur in an OVT or CROSS_PORT cell
    safe = {}
    for P, occ in pat_index.items():
        trs = {o[3] for o in occ}
        if "G" in P and "R" in P:
            # Rule 14(b),(c): both sidelights -> head-on, alter to starboard.  This is also an
            # admissible give-way action, so it is safe for every truth label in the band.
            safe[P] = "HEADON"
        elif "OVT" in trs or "CROSS_PORT" in trs:
            safe[P] = "GIVE"
        else:
            safe[P] = "STAND"
    # starboard crossing measure where the minimal safe policy must still say GIVE
    forced_give = []
    for r in rows:
        if r["truth"] == "CROSS_STBD" and r["kind"] == "iv":
            _, pats = patterns(cfg, (r["lo"] + r["hi"]) / 2)
            if any(safe[P] == "GIVE" for P in pats):
                forced_give.append((r["lo"], r["hi"]))
    width = sum(hi - lo for lo, hi in forced_give)
    return rows, pat_index, safe, forced_give, width


def report(out):
    for name in CONFIGS:
        rows, pidx, safe, fg, width = analyse(name)
        out.write(f"\n=== Configuration {name}: lights {CONFIGS[name]} ===\n")
        for r in rows:
            if r["kind"] == "pt":
                loc = f"theta = {fmt(r['lo'])}"
            else:
                loc = f"theta in ({fmt(r['lo'])}, {fmt(r['hi'])})"
            if r["lo"] < 0 and r["hi"] <= 0 and r["kind"] == "iv" and r["hi"] < -SIDE_FWD[1]:
                pass
            st = " ".join(f"{l}:{s[0]}" for l, s in r["status"].items())
            pats = "; ".join("{" + ",".join(p) + "}->" + d for p, d in r["patterns"])
            out.write(f"{loc:32s} truth={r['truth']:10s} [{st}]  {pats}  => {','.join(r['classes'])}\n")
        out.write("Patterns consistent with >1 truth label:\n")
        for P, occ in sorted(pidx.items(), key=lambda kv: sorted(kv[0])):
            trs = sorted({o[3] for o in occ})
            if len(trs) > 1:
                ivs = sorted({(o[1], o[2]) for o in occ})
                lo = min(i[0] for i in ivs); hi = max(i[1] for i in ivs)
                out.write(f"  {{{','.join(sorted(P))}}}: truths {trs}; theta-hull [{fmt(lo)}, {fmt(hi)}]; minimal safe decision {safe[P]}\n")
        hv = sum((r["hi"] - r["lo"]) for r in rows if r["kind"] == "iv" and "headon-variance" in r["classes"])
        un = sum((r["hi"] - r["lo"]) for r in rows if r["kind"] == "iv" and "UNSAFE" in r["classes"])
        co = sum((r["hi"] - r["lo"]) for r in rows if r["kind"] == "iv" and "conservative" in r["classes"])
        out.write(f"Naive-policy measure (both sides): head-on variance {fmt(hv)} deg, conservative {fmt(co)} deg, UNSAFE {fmt(un)} deg\n")
        out.write(f"Starboard-crossing arc where every safe pattern policy must say GIVE: "
                  f"{[(fmt(a), fmt(b)) for a, b in fg]}  total width {fmt(width)} deg\n")


if __name__ == "__main__":
    report(sys.stdout)
