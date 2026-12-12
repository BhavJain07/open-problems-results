"""Q1(a): exact map of true amounts x for which NO declaration permitted by 101.9(c)
satisfies the literal compliance test of 101.9(g) when the laboratory composite equals
the true amount.

Method: every rule and every (g) test switches only at multiples of 1/20 of the unit
(declared grids are multiples of 1/2, 1, 2, 5, 10; their 6/5, 4/5 and half-step points
are multiples of 1/20).  The conflict predicate is therefore constant on each open
interval between consecutive multiples of 1/20; we evaluate it exactly at every grid
point and at every midpoint and assemble exact intervals.
"""
from fractions import Fraction as Fr
import json, sys
import rules as R

STEP = Fr(1, 20)


def conflict(x, rule, cls, tie):
    decls = rule(x, tie=tie) if rule is not R.vitmin_pct else rule(x, tie)
    return all(isinstance(d, Fr) and not R.g_ok(x, d, cls) for d in decls)


def intervals(pred, X):
    """Exact union of intervals in [0,X] where pred holds; returns list of
    (lo, lo_closed, hi, hi_closed)."""
    n = int(X / STEP)
    pts = []
    for i in range(n + 1):
        g = i * STEP
        pts.append((g, pred(g)))
        if i < n:
            pts.append((g + STEP / 2, pred(g + STEP / 2)))
    out, cur = [], None
    for idx, (x, v) in enumerate(pts):
        is_grid = (idx % 2 == 0)
        if v and cur is None:
            cur = [x, is_grid, x, is_grid]  # start (a midpoint start means open at previous grid)
            if not is_grid:
                cur[0] = x - STEP / 2
                cur[1] = False
        elif v:
            cur[2], cur[3] = x, is_grid
        elif cur is not None:
            if not cur[3]:  # last true point was a midpoint -> interval open at this grid point
                cur[2] = x
            out.append(tuple(cur))
            cur = None
    if cur is not None:
        out.append(tuple(cur))
    # a run that ends on a midpoint and then hits a false grid point is open there (handled);
    return out


def fmt(iv):
    lo, lc, hi, hc = iv
    if lo == hi and lc and hc:
        return "{%s}" % lo
    return "%s%s, %s%s" % ("[" if lc else "(", lo, hi, "]" if hc else ")")


CASES = [
    # nutrient, rule, class, range, unit, provision
    ("calories", R.calories, "III", 200, "kcal", "(c)(1) vs (g)(5)"),
    ("total/sat/trans fat", R.fat_type, "III", 20, "g", "(c)(2),(2)(i),(2)(ii) vs (g)(5)"),
    ("cholesterol [cfr]", lambda x, tie: R.cholesterol(x, tie, "cfr"), "III", 60, "mg", "(c)(3) vs (g)(5)"),
    ("cholesterol [flg]", lambda x, tie: R.cholesterol(x, tie, "flg"), "III", 60, "mg", "App. H vs (g)(5)"),
    ("sodium", R.sodium, "III", 300, "mg", "(c)(4) vs (g)(5)"),
    ("total sugars / added sugars", lambda x, tie: R.gram(x, tie, omissible=True), "III", 20, "g", "(c)(6)(ii),(iii) vs (g)(5)"),
    ("protein / carb / fiber (Class II)", R.gram, "II", 20, "g", "(c)(6),(7) vs (g)(4)(ii)"),
    ("poly / mono fat (Class II)", R.fat_type, "II", 20, "g", "(c)(2)(iii),(iv) vs (g)(4)(ii)"),
    ("protein / fiber (Class I)", R.gram, "I", 12, "g", "(c)(6)(i),(7) vs (g)(4)(i)"),
    ("vitamin/mineral %DV (Class II)", R.vitmin_pct, "II", 120, "%DV", "(c)(8)(iii) vs (g)(4)(ii)"),
    ("vitamin/mineral %DV (Class I)", R.vitmin_pct, "I", 60, "%DV", "(c)(8)(iii) vs (g)(4)(i)"),
]


def main():
    res = {}
    for name, rule, cls, X, unit, prov in CASES:
        res[name] = {}
        for tie in ("up", "either"):
            ivs = intervals(lambda x: conflict(x, rule, cls, tie), Fr(X))
            measure = sum(hi - lo for lo, _, hi, _ in ivs)
            res[name][tie] = {"provision": prov, "unit": unit, "range": X,
                              "intervals": [fmt(iv) for iv in ivs],
                              "measure": str(measure)}
        print("== %s  [%s]  class %s  (x in [0,%s] %s)" % (name, prov, cls, X, unit))
        for tie in ("up", "either"):
            r = res[name][tie]
            ivs = r["intervals"]
            show = ivs if len(ivs) <= 12 else ivs[:8] + ["...(%d intervals)" % len(ivs)] + ivs[-2:]
            print("   tie=%-6s measure=%s  %s" % (tie, r["measure"], "  ".join(show)))
    json.dump(res, open("../work/conflicts.json", "w"), indent=1)


if __name__ == "__main__":
    main()
