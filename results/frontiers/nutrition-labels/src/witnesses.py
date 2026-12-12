"""Q2-Q4 witnesses (exact).

Q2  two (c)-conformant labels of the same food that disagree:
    (a) %DV basis ((d)(7)(ii): declared or actual amount): largest disagreement per
        nutrient and population; largest %DV printed next to "0 g".
    (b) calorie method ((c)(1)(i)(B) vs (C)/(F)): unbounded; explicit witnesses.
Q3  "0 g" per serving vs amount per container: (b)(8) servings rounding, (b)(12)/(e)(6)
    dual columns.
Q4  Open Food Facts energy check on conformant labels that declare fiber or use (C)/(F).
"""
from fractions import Fraction as Fr
import json
import rules as R
from calcheck import off_flag

OUT = {}


def canon(rule, x):
    return max(d for d in rule(x, tie="up") if isinstance(d, Fr))


# ---------------------------------------------------------------- Q2(a) %DV basis
def pct_basis():
    res = {}
    specs = [("fat", R.fat_type, Fr(1, 1000)), ("satfat", R.fat_type, Fr(1, 1000)),
             ("cholesterol", R.cholesterol, Fr(1, 100)), ("sodium", R.sodium, Fr(1, 10)),
             ("carb", R.gram, Fr(1, 1000)), ("fiber", R.gram, Fr(1, 1000)),
             ("added", R.gram, Fr(1, 1000)), ("protein", R.gram, Fr(1, 1000))]
    for grp in ("adult", "child13", "infant"):
        for n, rule, step in specs:
            if n not in R.DRV[grp]:
                continue
            drv = R.DRV[grp][n]
            best, bx, zero_best, zx = -1, None, -1, None
            N = int(min(2 * drv, 60 if drv < 400 else 3000) / step)
            for i in range(N + 1):
                x = i * step
                d = canon(rule, x)
                pa = R.nearest(100 * x / drv, 1)
                pd = R.nearest(100 * d / drv, 1)
                diff = max(abs(a - b) for a in pa for b in pd)
                if diff > best:
                    best, bx = diff, (x, d, min(pa), min(pd))
                if d == 0 and max(pa) > zero_best:
                    zero_best, zx = max(pa), x
            res["%s/%s" % (grp, n)] = {"max_disagreement_points": str(best),
                                       "witness_actual_declared_pctActual_pctDeclared": [str(v) for v in bx],
                                       "max_pct_next_to_zero": str(zero_best), "zero_witness": str(zx)}
            print("%DV", grp, n, "max diff", best, "at", [str(v) for v in bx], "| '0' with", zero_best, "% at x=", zx)
    OUT["pct_basis"] = res


# ---------------------------------------------------------------- Q2(b) calorie methods
def calorie_methods():
    ws = []
    # (i) insoluble non-digestible carbohydrate only (e.g. cellulose), 12 g per serving
    comp = {"protein": 0, "carb": 12, "fat": 0, "ndc_insol": 12}
    ws.append(("12 g insoluble fiber", R.energy(comp, "B"), R.energy(comp, "C")))
    # (ii) erythritol 30 g
    comp = {"protein": 0, "carb": 30, "fat": 0, "sa": {"erythritol": 30}}
    ws.append(("30 g erythritol", R.energy(comp, "B"), R.energy(comp, "C")))
    # (iii) bran-cereal-like serving: P 4, C 23 (fiber 10: 9 insoluble, 1 soluble), F 1
    comp = {"protein": 4, "carb": 23, "fat": 1, "ndc_insol": 9, "ndc_sol": 1}
    ws.append(("bran-like P4 C23 (fib 9+1) F1", R.energy(comp, "B"), R.energy(comp, "C")))
    res = []
    for name, eb, ec in ws:
        lb, lc = sorted(R.calories(eb)), sorted(R.calories(ec))
        res.append({"food": name, "E_B": str(eb), "labels_B": [str(v) for v in lb],
                    "E_C": str(ec), "labels_C": [str(v) for v in lc]})
        print("methods:", name, "B:", eb, "->", [str(v) for v in lb], " C:", ec, "->", [str(v) for v in lc])
    OUT["calorie_methods"] = res


# ---------------------------------------------------------------- Q3 per container
def per_container():
    res = {}
    # thresholds z below which the per-serving declaration is (or may be) zero
    Z = {"fat/sat/trans (shall be 0)": (Fr(1, 2), R.fat_type, "g"),
         "total/added sugars (may be 0)": (Fr(1, 2), R.gram, "g"),
         "sodium (shall be 0)": (Fr(5), R.sodium, "mg"),
         "calories (may be 0)": (Fr(5), R.calories, "kcal"),
         "cholesterol (may be 0; cfr nearest-5)": (Fr(5, 2), R.cholesterol, "mg")}
    # (b)(8)(i): declared S servings  <=> true n with nearest(n) = S
    def nmax(S):  # supremum of true servings n with declared S (not attained, half-up)
        S = Fr(S)
        return S + (Fr(1, 4) if 2 <= S < 5 else Fr(1, 2))
    tab = {}
    for name, (z, rule, u) in Z.items():
        row = {}
        for S in (2, Fr(5, 2), 3, 5, 8, 10, 17, 64, 100):
            row[str(S)] = str(z * nmax(S))
        tab[name] = {"unit": u, "sup_per_container_by_declared_servings": row}
    res["multiserving_no_container_column"] = tab
    # (b)(12)(i): 200%-300% of RACC sold individually -> per-container column, k in [2,3]
    dual = {}
    for name, (z, rule, u) in Z.items():
        best = None
        for i in range(0, 1000):
            x = z * i / 1000           # x < z: per-serving may/shall be 0
            if 0 not in rule(x, tie="up"):
                continue
            kx = 3 * x
            v = canon(rule, kx)
            if best is None or v > best[0]:
                best = (v, x)
        dual[name] = {"max_per_container_decl_with_0_per_serving_(k=3)": str(best[0]), "x": str(best[1]), "unit": u}
        print("dual column:", name, "per serving 0 ->", "per container", best[0], u, "at x=", best[1])
    res["dual_column_k3"] = dual
    OUT["per_container"] = res
    print("multiserving table:", json.dumps(tab, indent=0)[:600])


# ---------------------------------------------------------------- Q4 OFF with fiber/polyols
def off_witnesses():
    out = []
    # (1) method B, all-fiber food: label Calories E_d, carb C, fiber C (OFF adds 2/g)
    first = None
    for C in range(1, 40):
        E = 4 * Fr(C)
        Ed = canon(R.calories, E)
        comp = 4 * C + 2 * C
        if off_flag(Ed, comp, Fr(3, 10)):
            first = (C, Ed, comp); break
    out.append({"case": "method B, carbohydrate all dietary fiber (declared)", "carb=fiber": first[0],
                "label_kcal": str(first[1]), "OFF_computed": str(first[2])})
    print("OFF/B/fiber first error:", first)
    # (2) method C, insoluble fiber food
    for C in range(1, 40):
        Ed = canon(R.calories, Fr(0))
        comp = 6 * C
        if off_flag(Ed, comp, Fr(3, 10)):
            out.append({"case": "method C, carbohydrate all insoluble fiber", "carb=fiber": C, "label_kcal": "0", "OFF_computed": str(comp)}); print("OFF/C/insol first error C=", C); break
    # (3) erythritol not declared as sugar alcohol (voluntary): OFF counts it at 4 kcal/g
    for C in range(1, 40):
        if off_flag(Fr(0), 4 * C, Fr(3, 10)):
            out.append({"case": "method C/(F): erythritol, sugar alcohol not declared", "carb": C, "label_kcal": "0", "OFF_computed": str(4 * C)}); print("OFF/erythritol first error C=", C); break
    # (4) the bran-like example
    comp = {"protein": 4, "carb": 23, "fat": 1, "ndc_insol": 9, "ndc_sol": 1}
    Ed = canon(R.calories, R.energy(comp, "C"))
    offc = 4 * 23 + 4 * 4 + 9 * 1 + 2 * 10
    out.append({"case": "bran-like, method C", "label_kcal": str(Ed), "OFF_computed": str(offc),
                "error": off_flag(Ed, offc, Fr(3, 10))})
    print("bran-like: label", Ed, "OFF computed", offc, "flag", off_flag(Ed, offc, Fr(3, 10)))
    OUT["off"] = out


if __name__ == "__main__":
    calorie_methods()
    per_container()
    off_witnesses()
    pct_basis()
    json.dump(OUT, open("../work/witnesses.json", "w"), indent=1)
