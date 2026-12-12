"""Exact NowCast (PM) analysis: non-monotonicity, missing hours, documented variants.
Readings are lists, index h = hours ago (0 = current hour), None = missing.
Run: .venv/bin/python -I src/nowcast_audit.py"""
import os, sys, itertools, json
from fractions import Fraction as F
from decimal import Decimal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aqi_exact import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = open(os.path.join(ROOT, "work", "nowcast_audit.txt"), "w")
WIT = {}


def p(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.write(s + "\n")


def weight(vals, wmin=F(1, 2)):
    v = [x for x in vals if x is not None]
    hi, lo = max(v), min(v)
    if hi == 0:
        raise ZeroDivisionError("max = 0: scaled rate of change undefined (TAD step 3)")
    w = 1 - (hi - lo) / hi
    return max(w, wmin)


def nowcast(vals, variant="M1", wmin=F(1, 2)):
    """M1: skip missing hours in both sums (AirNow-Tech worked example result, python-aqi,
           AirMonitor); M2: printed AirNow-Tech formula, missing hour's weight kept in the
           denominator; M3: missing hours removed and the remaining readings re-indexed
           (the 'last 12 valid readings' reading)."""
    vals = [None if x is None else fr(x) for x in vals]
    if sum(x is not None for x in vals[:3]) < 2:
        return None
    if variant == "M3":
        vv = [x for x in vals if x is not None]
        w = weight(vv, wmin)
        return sum(x * w ** h for h, x in enumerate(vv)) / sum(w ** h for h in range(len(vv)))
    w = weight(vals, wmin)
    num = sum(x * w ** h for h, x in enumerate(vals) if x is not None)
    den = sum(w ** h for h, x in enumerate(vals) if x is not None or variant == "M2")
    return num / den


def nc_aqi(vals, variant="M1"):
    n = nowcast(vals, variant)
    if n is None:
        return None, None, None
    i = us_index("PM25", n)
    return n, i, us_category(i)


def show(vals):
    return "[" + ", ".join("--" if x is None else str(x) for x in vals) + "]"


# ---------------------------------------------------------------- 0. official example
ex = [21, None, 35, 49.2, 48.6, 53.7, 66.2, 69.2, 64.9, 50, 43, 34.9]
ex = [None if x is None else fr(str(x)) for x in ex]
for v in ("M1", "M2", "M3"):
    n, i, c = nc_aqi(ex, v)
    p(f"AirNow-Tech example {v}: NowCast {float(n):.6f} -> trunc {trunc_to(n, F(1, 10))} -> AQI {i} {c}")
p("  (forum prints the M2 denominator but reports the M1 value 28.409801 -> 28.4 -> 87)\n")

# ---------------------------------------------------------------- 1. non-monotonicity
p("== 1. Raising one past hour lowers the NowCast (and the category) ==")
best = None
for a in range(20, 41):                  # current hour
    for b in range(a + 1, 72):           # the other 11 hours
        base = [F(a)] + [F(b)] * 11
        n0 = nowcast(base)
        i0 = us_index("PM25", n0)
        for b2 in range(b + 1, 2 * b):   # raise the oldest hour
            new = base[:11] + [F(b2)]
            n1 = nowcast(new)
            i1 = us_index("PM25", n1)
            if us_category(i1) != us_category(i0) and i1 < i0:
                cand = (b2 - b, a, b, b2, n0, i0, n1, i1)
                if best is None or cand[:1] < best[:1]:
                    best = cand
                break
a, b, b2 = best[1], best[2], best[3]
base = [F(a)] + [F(b)] * 11
new = base[:11] + [F(b2)]
for name, vals in (("before", base), ("after", new)):
    n, i, c = nc_aqi(vals)
    p(f"  {name}: {show(vals)}  w={weight(vals)}  NowCast={float(n):.4f} -> {trunc_to(n, F(1, 10))} -> AQI {i} ({c})")
WIT["nonmono"] = dict(before=[str(x) for x in base], after=[str(x) for x in new])

# a cleaner hand-sized witness: search 12 readings of the form [a, b, b, ..., b, x]
p("\n  General fact: with w = min/max > 1/2, d NowCast / d c_max < 0 whenever the max is an old hour"
  " and the weighted mean of the other hours exceeds the current reading; see Lean NowCast.lean.")

# ---------------------------------------------------------------- 2. missing hour
p("\n== 2. One missing hour changes the category ==")
# (a) losing the highest reading RAISES the NowCast across a category boundary
found = None
for a in range(10, 40):
    for b in range(a + 1, 70):
        for top in range(b + 1, 2 * b + 1):
            full = [F(a)] + [F(b)] * 10 + [F(top)]
            miss = [F(a)] + [F(b)] * 10 + [None]
            n0, i0, c0 = nc_aqi(full)
            n1, i1, c1 = nc_aqi(miss)
            if c0 != c1 and i1 > i0:
                found = (full, miss)
                break
        if found:
            break
    if found:
        break
for name, vals in (("all 12 hours valid", found[0]), ("oldest (highest) hour missing", found[1])):
    n, i, c = nc_aqi(vals)
    p(f"  {name}: {show(vals)} w={weight(vals)} NowCast={float(n):.4f} -> AQI {i} ({c})")
WIT["missing_raises"] = dict(full=[str(x) for x in found[0]], miss=[None if x is None else str(x) for x in found[1]])

# (b) the three documented treatments of a missing hour give three different categories
p("\n  Same readings, three readings of the missing-hour rule:")
found = None
for a in range(5, 60, 1):
    for b in range(5, 80, 1):
        for c_ in range(5, 80, 1):
            vals = [F(a), None, F(b)] + [F(c_)] * 9
            cats = [nc_aqi(vals, v)[2] for v in ("M1", "M2", "M3")]
            if len(set(cats)) == 3:
                found = vals
                break
        if found:
            break
    if found:
        break
if found:
    for v in ("M1", "M2", "M3"):
        n, i, c = nc_aqi(found, v)
        p(f"  {v}: {show(found)} NowCast={float(n):.4f} -> AQI {i} ({c})")
    WIT["three_treatments"] = [None if x is None else str(x) for x in found]
else:
    p("  no witness with three distinct categories in the searched family; pairwise:")
    for a in range(5, 60):
        vals = [F(a), None] + [F(60)] * 10
        cats = [nc_aqi(vals, v)[2] for v in ("M1", "M2", "M3")]
        if len(set(cats)) >= 2:
            for v in ("M1", "M2", "M3"):
                n, i, c = nc_aqi(vals, v)
                p(f"  {v}: {show(vals)} NowCast={float(n):.4f} -> AQI {i} ({c})")
            WIT["treatments"] = [None if x is None else str(x) for x in vals]
            break

# (c) 2-of-3 rule: current hour missing still reported
vals = [None, F(12), F(80), F(80), F(80), F(80), F(80), F(80), F(80), F(80), F(80), F(80)]
n, i, c = nc_aqi(vals)
p(f"\n  current hour missing is still reported: {show(vals)} -> NowCast {float(n):.4f} -> AQI {i} ({c})")

# ---------------------------------------------------------------- 3. degenerate weights
p("\n== 3. Degenerate inputs for the TAD weight formula ==")
for vals in ([F(0)] * 12, [F(0), F(-2)] + [F(0)] * 10, [F(-1)] * 6 + [F(-3)] * 6, [F(2), F(-3)] + [F(5)] * 10):
    hi = max(vals); lo = min(vals)
    if hi == 0:
        p(f"  {show(vals)}: max = 0 -> step 3 divides by zero (TAD undefined); python-aqi uses w=1;"
          " AirMonitor clamps to [0.5,1]")
    else:
        w = 1 - (hi - lo) / hi
        p(f"  {show(vals)}: literal w = {w} ({'> 1: older hours weigh MORE' if w > 1 else '< 0' if w < 0 else 'ok'});"
          f" TAD step 5 clamps only from below")
        if w > 1:
            n = sum(x * w ** h for h, x in enumerate(vals)) / sum(w ** h for h in range(12))
            p(f"     literal NowCast = {float(n):.4f} (current hour weight {float(1 / sum(w ** h for h in range(12))):.2e})")

# ---------------------------------------------------------------- 4. chatch/nowcast-aqi emulation
p("\n== 4. chatch/nowcast-aqi (npm) reduce() emulation ==")


def chatch(c):
    """faithful transcription of nowcast() in nowcast-aqi.js (order recent->oldest)"""
    vals = [x for x in c if x is not None]
    hi, lo = max(vals), min(vals)
    w = 1 - (hi - lo) / hi
    if w <= F(1, 2):
        w = F(1, 2)
    s1 = c[0]
    for idx in range(1, len(c)):
        cur = c[idx]
        if not cur:
            continue
        s1 = s1 + cur * w ** idx
    s2 = c[0]
    for idx in range(1, len(c)):
        cur = c[idx]
        if not cur:
            continue
        if idx == 1:
            s2 = w ** 0
        s2 = s2 + w ** idx
    return s1 / s2


for vals in ([F(20)] * 12, [F(20), F(0)] + [F(20)] * 10, [F(0)] + [F(20)] * 11):
    p(f"  {show(vals)}: chatch {float(chatch(vals)):.4f}  vs  EPA {float(nowcast(vals)):.4f}")

json.dump(WIT, open(os.path.join(ROOT, "work", "nowcast_witnesses.json"), "w"), indent=1)
OUT.close()
