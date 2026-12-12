"""Exact encoding of the rounding rules of 21 CFR 101.9(c) and (d)(7)(ii) and the
compliance rules of 21 CFR 101.9(g).

Text source: CFR annual edition 2025, title 21 vol. 2, sec. 101.9 (govinfo XML,
identical in substance to the 2024 edition; eCFR lists no amendment after 2023-05-24).
A copy is in ../data/ecfr/101_9.txt.

All arithmetic is exact (fractions.Fraction).  A *rule* maps a true amount x >= 0 to
the set of declarations permitted by paragraph (c).  A declaration is a Fraction, or
one of the tokens
    LT1   = "less than 1 gram"           (c)(6),(6)(i)-(iv),(7)
    LT5MG = "less than 5 milligrams"     (c)(3)
    OMIT  = not declared (only where the text says the declaration "is not required")
    STAR  = asterisk "<2% of the Daily Value"  (c)(8)(iii)

Ambiguities are encoded as variants (see VARIANTS below and STATUS in RESULT.md):
  tie   : 'up'     -> exact half-way values round up (FDA Food Labeling Guide, App. H)
          'either' -> both neighbours are permitted (the CFR text is silent)
  chol  : 'cfr'    -> (c)(3) literally: <2 mg may be 0; 2-5 mg *may* be "less than 5 mg",
                      otherwise nearest 5 mg (so 2 <= x < 2.5 may be "0 mg")
          'flg'    -> Food Labeling Guide App. H: <2 -> 0, 2..5 -> "less than 5 mg" only,
                      >5 -> nearest 5 mg
"""
from fractions import Fraction as Fr
import math

LT1, LT5MG, OMIT, STAR = "<1g", "<5mg", "omit", "*"
HALF = Fr(1, 2)


def nearest(x, h, tie="up"):
    """Set of nearest multiples of h to x (exact).  tie='up' or 'either'."""
    x, h = Fr(x), Fr(h)
    q = x / h
    k = math.floor(q)
    frac = q - k
    if frac < HALF:
        return {h * k}
    if frac > HALF:
        return {h * (k + 1)}
    return {h * (k + 1)} if tie == "up" else {h * k, h * (k + 1)}


# ---------------------------------------------------------------- (c) rules
def calories(x, tie="up"):
    """(c)(1): nearest 5 kcal up to and including 50, nearest 10 above 50;
    amounts less than 5 kcal *may* be expressed as zero."""
    x = Fr(x)
    if x <= 50:
        s = nearest(x, 5, tie)
    else:
        s = nearest(x, 10, tie)
    if x < 5:
        s = s | {Fr(0)}
    return s


def fat_type(x, tie="up"):
    """(c)(2) total fat, (c)(2)(i) saturated, (ii) trans, (iii) poly, (iv) mono:
    nearest 0.5 g below 5 g, nearest 1 g above 5 g; less than 0.5 g *shall* be zero.
    x == 5 is covered by neither clause of the text; both readings give 5."""
    x = Fr(x)
    if x < HALF:
        return {Fr(0)}
    if x < 5:
        return nearest(x, HALF, tie)
    if x == 5:
        return {Fr(5)}
    return nearest(x, 1, tie)


def cholesterol(x, tie="up", chol="cfr"):
    """(c)(3)."""
    x = Fr(x)
    if chol == "flg":
        if x < 2:
            return {Fr(0)}
        if x <= 5:
            return {LT5MG}
        return nearest(x, 5, tie)
    s = set(nearest(x, 5, tie))
    if x < 2:
        s |= {Fr(0), OMIT}           # "may state the cholesterol content as zero" / not required
    if 2 <= x <= 5:
        s |= {LT5MG}                  # "may be stated as less than 5 milligrams"
    return s


def sodium(x, tie="up"):
    """(c)(4): zero below 5 mg, nearest 5 mg for 5-140 mg, nearest 10 mg above 140 mg."""
    x = Fr(x)
    if x < 5:
        return {Fr(0)}
    if x <= 140:
        return nearest(x, 5, tie)
    return nearest(x, 10, tie)


def gram(x, tie="up", omissible=False):
    """(c)(6) total carbohydrate, (6)(i) fiber, (A),(B) soluble/insoluble, (ii) total
    sugars, (iii) added sugars, (iv) sugar alcohol, (7) protein: nearest gram; below 1 g
    "less than 1 gram" may be used; below 0.5 g the content may be expressed as zero.
    omissible: fiber, total sugars, added sugars may be omitted below 1 g."""
    x = Fr(x)
    s = set(nearest(x, 1, tie))
    if x < 1:
        s.add(LT1)
        if omissible:
            s.add(OMIT)
    if x < HALF:
        s.add(Fr(0))
    return s


def vitmin_pct(p, tie="up"):
    """(c)(8)(iii): %DV of vitamins/minerals: nearest 2% up to and including 10%,
    nearest 5% above 10% up to and including 50%, nearest 10% above 50%.
    Below 2% the nutrient need not be declared, may be declared by zero, or by an
    asterisk.  p is the exact percentage 100*amount/RDI."""
    p = Fr(p)
    if p <= 10:
        s = nearest(p, 2, tie)
    elif p <= 50:
        s = nearest(p, 5, tie)
    else:
        s = nearest(p, 10, tie)
    if p < 2:
        s = s | {Fr(0), STAR, OMIT}
    return s


def macro_pct(actual, declared, drv, tie="up", basis="either"):
    """(d)(7)(ii): percent of DRV to the nearest whole percent, computed from either the
    declared amount or the actual amount (basis = 'declared' | 'actual' | 'either').
    A non-numeric declaration (e.g. "<1 g") cannot be divided, so the actual basis is
    then the only one available."""
    out = set()
    if basis in ("actual", "either"):
        out |= nearest(Fr(100) * Fr(actual) / drv, 1, tie)
    if basis in ("declared", "either") and isinstance(declared, Fr):
        out |= nearest(Fr(100) * declared / drv, 1, tie)
    return out


RULES = {
    "calories": calories, "fat": fat_type, "satfat": fat_type, "trans": fat_type,
    "poly": fat_type, "mono": fat_type, "cholesterol": cholesterol, "sodium": sodium,
    "carb": gram, "fiber": lambda x, tie="up": gram(x, tie, omissible=True),
    "soluble": gram, "insoluble": gram,
    "sugars": lambda x, tie="up": gram(x, tie, omissible=True),
    "added": lambda x, tie="up": gram(x, tie, omissible=True),
    "sugaralc": gram, "protein": gram,
}

# (c)(9) DRVs: adults & children >=4, infants 0-12 mo, children 1-3, pregnant/lactating
DRV = {
    "adult": {"fat": 78, "satfat": 20, "cholesterol": 300, "carb": 275, "sodium": 2300,
              "fiber": 28, "protein": 50, "added": 50},
    "infant": {"fat": 30, "carb": 95, "protein": 11},          # (c)(9) and (c)(7)(iii)
    "child13": {"fat": 39, "satfat": 10, "cholesterol": 300, "carb": 150, "sodium": 1500,
                "fiber": 14, "protein": 13, "added": 25},
    "preg": {"fat": 78, "satfat": 20, "cholesterol": 300, "carb": 275, "sodium": 2300,
             "fiber": 28, "protein": 71, "added": 50},
}
DRV = {g: {k: Fr(v) for k, v in d.items()} for g, d in DRV.items()}

# (c)(8)(iv) RDIs used below (adult/child>=4, infant, child 1-3, pregnant/lactating)
RDI = {
    "vitD": (20, 10, 15, 15), "calcium": (1300, 260, 700, 1300), "iron": (18, 11, 7, 27),
    "potassium": (4700, 700, 3000, 5100), "vitA": (900, 500, 300, 1300),
    "vitC": (90, 50, 15, 120), "thiamin": (Fr(12, 10), Fr(3, 10), Fr(5, 10), Fr(14, 10)),
    "riboflavin": (Fr(13, 10), Fr(4, 10), Fr(5, 10), Fr(16, 10)),
    "niacin": (16, 4, 6, 18), "vitB6": (Fr(17, 10), Fr(3, 10), Fr(5, 10), 2),
    "folate": (400, 80, 150, 600), "vitB12": (Fr(24, 10), Fr(5, 10), Fr(9, 10), Fr(28, 10)),
    "phosphorus": (1250, 275, 460, 1250), "magnesium": (420, 75, 80, 400),
    "zinc": (11, 3, 3, 13),
}
GROUP_INDEX = {"adult": 0, "infant": 1, "child13": 2, "preg": 3}


def rdi(nutrient, group="adult"):
    return Fr(RDI[nutrient][GROUP_INDEX[group]])


# ---------------------------------------------------------------- calories (c)(1)(i)
SUGAR_ALCOHOL_KCAL = {  # (c)(1)(i)(F)
    "isomalt": Fr(2), "lactitol": Fr(2), "xylitol": Fr(24, 10), "maltitol": Fr(21, 10),
    "sorbitol": Fr(26, 10), "hsh": Fr(3), "mannitol": Fr(16, 10), "erythritol": Fr(0),
}


def energy(comp, method):
    """True energy per serving by a method of (c)(1)(i), applied to actual amounts.
    comp keys: protein, carb (total, by difference, includes fiber, other non-digestible
    carbohydrate and sugar alcohols), fat, ndc_sol, ndc_insol (non-digestible
    carbohydrate, soluble/insoluble), sa (dict sugar alcohol -> grams).
      'B' : 4 P + 4 C + 9 F                                       (c)(1)(i)(B)
      'C' : 4 P + 4 (C - NDC - SA) + 2 NDC_sol + sum f_i SA_i + 9 F (c)(1)(i)(C),(F)
    Methods (A) specific Atwater factors, (D) FDA-approved specific factors and
    (E) bomb calorimetry use food-specific data and are not modelled numerically."""
    P, C, F = Fr(comp.get("protein", 0)), Fr(comp.get("carb", 0)), Fr(comp.get("fat", 0))
    if method == "B":
        return 4 * P + 4 * C + 9 * F
    if method == "C":
        ns, ni = Fr(comp.get("ndc_sol", 0)), Fr(comp.get("ndc_insol", 0))
        sa = {k: Fr(v) for k, v in comp.get("sa", {}).items()}
        avail = C - ns - ni - sum(sa.values())
        assert avail >= 0
        return 4 * P + 4 * avail + 2 * ns + sum(SUGAR_ALCOHOL_KCAL[k] * v for k, v in sa.items()) + 9 * F
    raise ValueError(method)


# ---------------------------------------------------------------- (g) compliance
CLASS_I_ALLOWED = {"protein", "fiber", "soluble", "insoluble", "vitmin"}       # (g)(4)(i)
CLASS_II_ALLOWED = {"protein", "carb", "fiber", "soluble", "insoluble", "poly", "mono", "vitmin"}  # (g)(4)(ii)
THIRD_GROUP = {"calories", "sugars", "added", "fat", "satfat", "trans", "cholesterol", "sodium"}  # (g)(5)


def g_ok(lab, declared, cls):
    """Literal (g) test for a numeric declaration, ignoring the analytical-variability
    proviso and the 'reasonable excess/deficiency' sentence (g)(6) (which only relaxes
    the other side).  cls in {'I','II','III'}.  Non-numeric declarations are not tested
    (the text gives no numeric value to compare with)."""
    if not isinstance(declared, Fr):
        return True
    lab = Fr(lab)
    if cls == "I":
        return lab >= declared
    if cls == "II":
        return lab >= Fr(4, 5) * declared
    if cls == "III":
        return lab <= Fr(6, 5) * declared
    raise ValueError(cls)


# ---------------------------------------------------------------- (b)(8) servings
def servings_declared(n, tie="up"):
    """(b)(8)(i): nearest whole number, except between 2 and 5 servings: nearest 0.5."""
    n = Fr(n)
    if 2 <= n <= 5:
        return nearest(n, HALF, tie)
    return nearest(n, 1, tie)
