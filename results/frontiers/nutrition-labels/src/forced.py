"""Q1(b): internal-consistency checks that every (c)-conformant label is FORCED to fail.

(1) Monotone nesting (child <= parent with the same rule) can always be satisfied:
    the canonical (tie='up', numeric) choice of every rule is monotone; checked here on
    a fine grid, proved in Lean (Formal/NutritionLabels/Rounding.lean).
(2) Additive checks  sum(children declared) <= parent declared:
      fats : sat + trans + poly + mono <= total fat         ((c)(2)(i)-(iv) vs (c)(2))
      carbs: fiber + total sugars + sugar alcohol <= total carbohydrate ((c)(6))
      fiber: soluble + insoluble = dietary fiber             ((c)(6)(i)(A),(B))
    For a checker that is as lenient as possible ("<1 g" and omitted children count 0,
    a "<1 g" parent counts 1) we compute the largest FORCED excess
        max over true compositions of  min over permitted labels (sum children - parent)
    by dynamic programming on a 1/100-g grid, and report exact witnesses.
"""
from fractions import Fraction as Fr
import json
import rules as R


def numeric_min(decls):
    return min((d if isinstance(d, Fr) else Fr(0)) for d in decls)


def numeric_max_parent(decls):
    return max((d if isinstance(d, Fr) else Fr(1)) for d in decls)


def canonical(rule, x):
    s = [d for d in rule(x, tie="up") if isinstance(d, Fr)]
    # canonical choice = the nearest-increment value (the general rule of the paragraph)
    return max(s) if s else None


def check_monotone():
    out = {}
    grid = [Fr(i, 100) for i in range(0, 30001)]
    for name in ["calories", "fat", "cholesterol", "sodium", "carb"]:
        rule = R.RULES[name]
        prev, ok = None, True
        for x in grid:
            v = canonical(rule, x)
            if prev is not None and v < prev:
                ok = False
                out[name] = "NOT monotone at %s" % x
                break
            prev = v
        if ok:
            out[name] = "monotone on [0,300] step 1/100"
    return out


def forced_excess(child_rule, parent_rule, nchild, Fmax, step=Fr(1, 100)):
    """For each parent true value F on the grid, max over children (c_i >= 0, sum <= F)
    of sum_i min_numeric(child_i) - max_numeric(parent(F)).  Returns best (excess, F,
    children)."""
    N = int(Fmax / step)
    gain = [numeric_min(child_rule(i * step, tie="up")) for i in range(N + 1)]
    # also 'either' ties: min over both -> numeric_min with tie='either' is <= ; use
    # the tie-robust version (min over all tie variants)
    gain_e = [numeric_min(child_rule(i * step, tie="either")) for i in range(N + 1)]
    gain = [min(a, b) for a, b in zip(gain, gain_e)]
    NEG = Fr(-10 ** 9)
    # best[k][c] = max total gain using k children with total capacity exactly <= c
    best = [0 * Fr(0)] * (N + 1)  # k = 0: gain 0 for any capacity
    choice = [[[] for _ in range(N + 1)]]
    best = [Fr(0)] * (N + 1)
    arg = [[()] * (N + 1)]
    cur, curarg = best, [()] * (N + 1)
    for k in range(nchild):
        nxt = [NEG] * (N + 1)
        nxtarg = [()] * (N + 1)
        for c in range(N + 1):
            b, ba = NEG, ()
            for u in range(c + 1):
                v = cur[c - u] + gain[u]
                if v > b:
                    b, ba = v, curarg[c - u] + (u,)
            nxt[c], nxtarg[c] = b, ba
        cur, curarg = nxt, nxtarg
    results = []
    for c in range(N + 1):
        F = c * step
        par = max(numeric_max_parent(parent_rule(F, tie="up")), numeric_max_parent(parent_rule(F, tie="either")))
        results.append((cur[c] - par, F, tuple(u * step for u in curarg[c])))
    return results


def main():
    out = {"monotone": check_monotone()}
    print(out["monotone"])

    fats = forced_excess(R.fat_type, R.fat_type, 4, Fr(12))
    top = max(fats, key=lambda t: (t[0], -t[1]))
    lowest = {}
    for ex, F, ch in fats:
        if ex > 0 and ex not in lowest:
            lowest[ex] = (F, ch)
    print("FATS: max forced excess on grid:", top)
    print("FATS: smallest total fat forcing each excess:", {str(k): (str(v[0]), [str(c) for c in v[1]]) for k, v in sorted(lowest.items())})
    out["fats"] = {"max": [str(top[0]), str(top[1]), [str(c) for c in top[2]]],
                   "first": {str(k): (str(v[0]), [str(c) for c in v[1]]) for k, v in sorted(lowest.items())}}

    gramc = lambda x, tie="up": R.gram(x, tie, omissible=True)
    carbs = forced_excess(gramc, R.gram, 3, Fr(15))
    top = max(carbs, key=lambda t: (t[0], -t[1]))
    lowest = {}
    for ex, F, ch in carbs:
        if ex > 0 and ex not in lowest:
            lowest[ex] = (F, ch)
    print("CARBS: max forced excess:", top)
    print("CARBS: smallest carb forcing each excess:", {str(k): (str(v[0]), [str(c) for c in v[1]]) for k, v in sorted(lowest.items())})
    out["carbs"] = {"max": [str(top[0]), str(top[1]), [str(c) for c in top[2]]],
                    "first": {str(k): (str(v[0]), [str(c) for c in v[1]]) for k, v in sorted(lowest.items())}}

    # soluble + insoluble vs fiber: forced inequality (both directions)
    ws = []
    for i in range(100, 601):
        for j in range(100, 601):
            s, t = Fr(i, 100), Fr(j, 100)
            f = s + t
            sd = {d for d in R.gram(s, "either") if isinstance(d, Fr)}
            td = {d for d in R.gram(t, "either") if isinstance(d, Fr)}
            fd = {d for d in R.gram(f, "either") if isinstance(d, Fr)}
            if all(a + b != c for a in sd for b in td for c in fd):
                ws.append((s, t, f, min(a + b for a in sd for b in td) - max(fd), max(a + b for a in sd for b in td) - min(fd)))
    under = [w for w in ws if w[4] < 0]
    over = [w for w in ws if w[3] > 0]
    print("FIBER: #grid witnesses sol+insol != fiber:", len(ws), " e.g. under", [str(v) for v in under[0][:3]], " over", [str(v) for v in over[0][:3]])
    out["fiber"] = {"count_grid_1_to_6": len(ws), "under_example": [str(v) for v in under[0][:3]],
                    "over_example": [str(v) for v in over[0][:3]]}
    json.dump(out, open("../work/forced.json", "w"), indent=1)


if __name__ == "__main__":
    main()
