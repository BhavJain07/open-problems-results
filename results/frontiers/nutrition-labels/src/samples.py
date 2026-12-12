"""Audit of the sample labels printed in 21 CFR 101.9 (CFR 2025 ed., images
ER27MY16.001-.004/.008/.010, ER21DE18.010-.013, ER24MR23.011-.014; transcribed by hand
from ../data/img, see TRANSCRIPTION NOTES in RESULT.md).

For every printed number we ask whether SOME true composition makes it permitted:
  * amount: is it a value some true amount rounds to under (c)?  (grid membership)
  * macronutrient %DV: in macro_pct(actual, declared) for some actual in the preimage
  * vitamin/mineral %DV: in vitmin_pct(p) for some p with the declared amount, where the
    true amount may lie anywhere within +-u/2 of the printed amount (u = 10 mg for
    potassium/calcium amounts > 140 mg as in the Food Labeling Guide, 5 mg for other
    mg amounts >= 5, else one unit in the last printed digit)  -- deliberately generous
  * calories: some (P,C,F) in the preimages with 4P+4C+9F in the calorie preimage
    (method B); if not, the label needs a non-4-4-9 method.
  * dual columns: per-column checks plus existence of a per-serving amount x whose
    rounding gives column 1 and whose k-multiple rounds to column 2.
"""
from fractions import Fraction as Fr
import json
import rules as R
from calcheck import preimage, Iv

F = Fr
MACRO_RULE = {"fat": R.fat_type, "satfat": R.fat_type, "trans": R.fat_type, "poly": R.fat_type,
              "mono": R.fat_type, "cholesterol": R.cholesterol, "sodium": R.sodium, "carb": R.gram,
              "fiber": R.gram, "sugars": R.gram, "added": R.gram, "protein": R.gram,
              "soluble": R.gram, "insoluble": R.gram}

L1 = {"calories": 230, "fat": (8, 10), "satfat": (1, 5), "trans": 0, "cholesterol": (0, 0),
      "sodium": (160, 7), "carb": (37, 13), "fiber": (4, 14), "sugars": 12, "added": (10, 20),
      "protein": 3, "vit": {"vitD": ("2", 10), "calcium": ("260", 20), "iron": ("8", 45), "potassium": ("235", 6)}}
LABELS = {
 "(d)(12) standard vertical / side-by-side, and (d)(8) text": ("adult", L1),
 "(d)(12) vertical with voluntary": ("adult", {
    "calories": 140, "fat": ("1.5", 2), "satfat": (0, 0), "trans": 0, "poly": "0.5", "mono": "0.5",
    "cholesterol": (0, 0), "sodium": (160, 7), "carb": (22, 8), "fiber": (2, 7), "soluble": "<1",
    "insoluble": 1, "sugars": 9, "added": (8, 16), "protein": (9, 18),
    "vit": {"vitD": ("2", 10), "calcium": ("130", 10), "iron": ("4.5", 25), "potassium": ("115", 2),
            "vitA": ("90", 10), "vitC": ("9", 10), "thiamin": ("0.3", 25), "riboflavin": ("0.3", 25),
            "niacin": ("4", 25), "vitB6": ("0.4", 25), "folate": ("200", 50), "vitB12": ("0.6", 25),
            "phosphorus": ("100", 8), "magnesium": ("25", 6), "zinc": ("3", 25)}}),
 "(d)(11)(iii) tabular": ("adult", {
    "calories": 170, "fat": ("1.5", 2), "satfat": ("0.5", 3), "trans": "0.5", "cholesterol": (0, 0),
    "sodium": (280, 12), "carb": (36, 13), "fiber": (2, 7), "sugars": 1, "added": (1, 2), "protein": 4,
    "vit": {"vitD": ("0", 0), "calcium": ("80", 6), "iron": ("1", 6), "potassium": ("470", 10)}}),
 "(d)(13) aggregate: wheat squares": ("adult", {
    "calories": 130, "fat": (0, 0), "satfat": (0, 0), "trans": 0, "cholesterol": (0, 0), "sodium": (0, 0),
    "carb": (29, 11), "fiber": (3, 11), "sugars": 8, "added": (8, 16), "protein": 4,
    "vit": {"vitD": ("2", 10), "calcium": ("0", 0), "iron": ("2", 10), "potassium": ("125", 4)}}),
 "(d)(13) aggregate: corn flakes": ("adult", {
    "calories": 70, "fat": (0, 0), "satfat": (0, 0), "trans": 0, "cholesterol": (0, 0), "sodium": (200, 9),
    "carb": (17, 6), "fiber": (1, 4), "sugars": 6, "added": (5, 10), "protein": 1,
    "vit": {"vitD": ("2", 10), "calcium": ("0", 0), "iron": ("1", 6), "potassium": ("25", 1)}}),
 "(d)(13) aggregate: mixed grain flakes": ("adult", {
    "calories": 100, "fat": (0, 0), "satfat": (0, 0), "trans": 0, "cholesterol": (0, 0), "sodium": (120, 5),
    "carb": (24, 9), "fiber": (1, 4), "sugars": 13, "added": (13, 26), "protein": 1,
    "vit": {"vitD": ("0", 0), "calcium": ("0", 0), "iron": ("4", 20), "potassium": ("30", 1)}}),
 "(e)(5) dual forms: dry mix": ("adult", {
    "calories": 170, "fat": ("1.5", 2), "satfat": (1, 5), "trans": 0, "cholesterol": (0, 0),
    "sodium": (300, 13), "carb": (36, 13), "fiber": ("<1", 2), "sugars": 18, "added": (18, 36), "protein": 2,
    "vit": {"vitD": ("0", 0), "calcium": ("100", 8), "iron": ("1", 6), "potassium": ("40", 0)}}),
 "(e)(5) dual forms: baked": ("adult", {
    "calories": 300, "fat": (16, 21), "satfat": (5, 25), "trans": 0, "cholesterol": (60, 20),
    "sodium": (375, 16), "carb": (36, 13), "fiber": ("<1", 2), "sugars": 18, "added": (18, 36), "protein": 3,
    "vit": {"vitD": ("0", 0), "calcium": ("100", 8), "iron": ("1", 6), "potassium": ("40", 0)}}),
 "(e)(6) per serving (also tabular (e)(6)(ii))": ("adult", {
    "calories": 220, "fat": (5, 6), "satfat": (2, 10), "trans": 0, "cholesterol": (15, 5),
    "sodium": (240, 10), "carb": (35, 13), "fiber": (6, 21), "sugars": 7, "added": (4, 8), "protein": 9,
    "vit": {"vitD": ("5", 25), "calcium": ("200", 15), "iron": ("1", 6), "potassium": ("470", 10)}}),
 "(e)(6) per container": ("adult", {
    "calories": 440, "fat": (10, 13), "satfat": (4, 20), "trans": 0, "cholesterol": (30, 10),
    "sodium": (480, 21), "carb": (70, 25), "fiber": (12, 43), "sugars": 14, "added": (8, 16), "protein": 18,
    "vit": {"vitD": ("10", 50), "calcium": ("400", 30), "iron": ("2", 10), "potassium": ("940", 20)}}),
 "(e)(6) per 1/2 muffin": ("adult", {
    "calories": 380, "fat": (16, 21), "satfat": (3, 15), "trans": 0, "cholesterol": (50, 17),
    "sodium": (480, 21), "carb": (56, 20), "fiber": (2, 7), "sugars": 32, "added": (30, 60), "protein": 3,
    "vit": {"vitD": ("0.1", 0), "calcium": ("40", 4), "iron": ("2", 10), "potassium": ("190", 4)}}),
 "(e)(6) per 1 muffin": ("adult", {
    "calories": 760, "fat": (32, 41), "satfat": (6, 30), "trans": 0, "cholesterol": (100, 33),
    "sodium": (960, 42), "carb": (112, 41), "fiber": (4, 14), "sugars": 64, "added": (60, 120), "protein": 6,
    "vit": {"vitD": ("0.2", 2), "calcium": ("80", 6), "iron": ("4", 20), "potassium": ("380", 8)}}),
 "(f) simplified (oil)": ("adult", {
    "calories": 130, "fat": (14, 18), "satfat": (2, 10), "trans": 2, "poly": 4, "mono": 6,
    "sodium": (0, 0), "carb": (0, 0), "protein": 0, "vit": {}}),
 "(j)(5)(ii) infants": ("infant", {
    "calories": 25, "fat": (0, 0), "satfat": 0, "trans": 0, "cholesterol": 0, "sodium": 75,
    "carb": (5, 5), "fiber": 1, "sugars": 3, "added": 0, "protein": (0, 0),
    "vit": {"vitD": ("0", 0), "calcium": ("10", 4), "iron": ("1", 10), "potassium": ("230", 35)}}),
 "(j)(5)(iii) children 1-3 [iron row illegible: read 0.6 mg]": ("child13", {
    "calories": 70, "fat": ("1.5", 4), "satfat": ("0.5", 5), "trans": 0, "cholesterol": (10, 3),
    "sodium": (240, 16), "carb": (11, 7), "fiber": (1, 7), "sugars": 1, "added": (1, 4), "protein": (3, 23),
    "vit": {"vitD": ("0", 0), "calcium": ("35", 6), "iron": ("0.6", 8), "potassium": ("30", 0)}}),
 "(j)(5)(iii) children 1-3 [iron row illegible: read 0.8 mg]": ("child13", {
    "vit": {"iron": ("0.8", 8)}}),
 "(j)(13) tabular small package": ("adult", {
    "calories": 90, "fat": (2, 3), "satfat": (1, 5), "trans": "0.5", "cholesterol": (10, 3),
    "sodium": (200, 9), "carb": (15, 5), "fiber": (0, 0), "sugars": 14, "added": (13, 26), "protein": 3,
    "vitpct": {"vitD": 0, "calcium": 6, "iron": 6, "potassium": 10}}),
 "(j)(13) linear small package (mint)": ("adult", {
    "calories": 5, "fat": (0, 0), "satfat": (0, 0), "trans": 0, "cholesterol": (0, 0), "sodium": (0, 0),
    "carb": (2, 1), "fiber": (0, 0), "sugars": 2, "added": (2, 4), "protein": 0,
    "vitpct": {"vitD": 0, "calcium": 0, "iron": 0, "potassium": 6}}),
}
DUAL = [("(e)(6) per serving (also tabular (e)(6)(ii))", "(e)(6) per container", 2),
        ("(e)(6) per 1/2 muffin", "(e)(6) per 1 muffin", 2)]


def decl(v):
    if isinstance(v, str) and v.startswith("<"):
        return R.LT1
    return F(v)


def amount_ok(rule, d, lo=0, hi=None):
    hi = hi if hi is not None else (d + 20 if isinstance(d, Fr) else 2)
    return preimage(rule, d, "either", max(0, (d - 20) if isinstance(d, Fr) else 0), hi)


def vit_pct_ok(nutr, amt_str, pct, group):
    d = F(amt_str)
    if nutr in ("potassium", "calcium") and d > 140:
        u = F(10)
    elif "." in amt_str:
        u = F(1, 10 ** len(amt_str.split(".")[1]))
    elif nutr in ("potassium", "calcium", "phosphorus", "magnesium", "sodium") and d >= 5:
        u = F(5)
    else:
        u = F(1)
    rdi = R.rdi(nutr, group)
    lo, hi = max(F(0), d - u / 2), d + u / 2
    n = 400
    for i in range(n + 1):
        x = lo + (hi - lo) * i / n
        if F(pct) in R.vitmin_pct(100 * x / rdi, "either"):
            return True, None
    return False, "%%DV %s%% impossible: amount %s (true in [%s,%s]) gives %s-%s%% of RDI %s" % (
        pct, amt_str, lo, hi, float(100 * lo / rdi), float(100 * hi / rdi), rdi)


def audit(name, group, lab):
    issues = []
    pres = {}
    for n, v in lab.items():
        if n in ("vit", "vitpct", "calories"):
            continue
        amt, pct = (v if isinstance(v, tuple) else (v, None))
        d = decl(amt)
        rule = MACRO_RULE[n]
        if isinstance(d, Fr):
            ivs = preimage(rule, d, "either", max(0, d - 20), d + 20)
        else:
            ivs = [Iv(0, True, 1, False)]
        pres[n] = ivs
        if not ivs:
            issues.append("%s %s: not a value permitted by (c) for any true amount" % (n, amt))
            continue
        if pct is not None:
            drv = R.DRV[group][n]
            ok = False
            for iv in ivs:
                for i in range(201):
                    x = iv.lo + (iv.hi - iv.lo) * i / 200
                    if not (iv.lo <= x <= iv.hi):
                        continue
                    if F(pct) in R.macro_pct(x, d, drv, "either", "either"):
                        ok = True
                        break
            if not ok:
                issues.append("%s %s %s%%: %%DV impossible (DRV %s)" % (n, amt, pct, drv))
    if "calories" in lab:
        E = F(lab["calories"])
        Epre = preimage(R.calories, E, "either", max(0, E - 20), E + 20)
        if not Epre:
            issues.append("calories %s not permitted for any energy" % E)
        elif all(k in pres for k in ("protein", "carb", "fat")):
            ok = any((ip.scale(4) + ic.scale(4) + jf.scale(9)).meet(ie).nonempty()
                     for ip in pres["protein"] for ic in pres["carb"] for jf in pres["fat"] for ie in Epre)
            if not ok:
                issues.append("calories %s not reachable by 4-4-9 from the declared macronutrients" % E)
    for nutr, (amt, pct) in lab.get("vit", {}).items():
        ok, msg = vit_pct_ok(nutr, amt, pct, group)
        if not ok:
            issues.append("%s: %s" % (nutr, msg))
    for nutr, pct in lab.get("vitpct", {}).items():
        allowed = set()
        for i in range(0, 20001):
            allowed |= {x for x in R.vitmin_pct(F(i, 100), "either") if isinstance(x, Fr)}
        if F(pct) not in allowed:
            issues.append("%s %s%%: not an increment allowed by (c)(8)(iii)" % (nutr, pct))
    return issues


def dual(a, b, k):
    issues = []
    la, lb = LABELS[a][1], LABELS[b][1]
    for n in la:
        if n in ("vit", "vitpct"):
            continue
        va = la[n][0] if isinstance(la[n], tuple) else la[n]
        vb = lb[n][0] if isinstance(lb[n], tuple) else lb[n]
        rule = R.calories if n == "calories" else MACRO_RULE[n]
        da, db = decl(va), decl(vb)
        pa = preimage(rule, da, "either", max(0, da - 20), da + 20)
        pb = preimage(rule, db, "either", max(0, db - 40), db + 40)
        ok = any(ia.scale(k).meet(ib).nonempty() for ia in pa for ib in pb)
        if not ok:
            issues.append("%s: %s per serving and %s per %sx are jointly impossible" % (n, va, vb, k))
    return issues


def main():
    report = {}
    for name, (group, lab) in LABELS.items():
        iss = audit(name, group, lab)
        report[name] = iss
        print("%-60s %s" % (name, "OK" if not iss else ""))
        for s in iss:
            print("      !!", s)
    for a, b, k in DUAL:
        iss = dual(a, b, k)
        report["DUAL " + a + " | " + b] = iss
        print("DUAL %s | %s: %s" % (a, b, "OK" if not iss else iss))
    json.dump(report, open("../work/samples.json", "w"), indent=1)


if __name__ == "__main__":
    main()
