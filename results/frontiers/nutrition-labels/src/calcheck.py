"""Q4: calorie-versus-macronutrient checks on rule-conformant labels.

A label is method-B-conformant for a composition (P,C,F) if every declared value is
permitted by 101.9(c) for the true amount and the declared calories are permitted by
(c)(1) for E = 4P+4C+9F (method (c)(1)(i)(B), the 4-4-9 method itself).  Only numeric
declarations are used ("<1 g" is excluded; a checker cannot evaluate it).

For each declared calorie value E_d we compute exactly the set of possible
    D = E_d - (4 P_d + 4 C_d + 9 F_d)
over all method-B-conformant labels, by interval feasibility on the preimages.

Then we emulate the Open Food Facts data-quality test (openfoodfacts-server,
lib/ProductOpener/DataQualityFood.pm, check_nutrition_data_energy_computation, and
Nutrition.pm %energy_from_nutrients, commit 80dd1a4d of 2026-12-12):
   computed = 4 (carb - polyols) + 2.4 polyols + 4 protein + 9 fat + 2 fiber
   error   if computed < 0.7 E - 5  or computed > 1.3 E + 5      ("does-not-match")
   warning if computed < 0.85 E - 5 or computed > 1.15 E + 5     ("may-not-match")
   only if E > 13 or computed > 13 (kcal).
"""
from fractions import Fraction as Fr
import json, itertools
import rules as R


class Iv:
    """Interval with open/closed ends."""
    def __init__(self, lo, lc, hi, hc):
        self.lo, self.lc, self.hi, self.hc = Fr(lo), lc, Fr(hi), hc

    def nonempty(self):
        return self.lo < self.hi or (self.lo == self.hi and self.lc and self.hc)

    def __add__(self, o):
        return Iv(self.lo + o.lo, self.lc and o.lc, self.hi + o.hi, self.hc and o.hc)

    def scale(self, a):
        return Iv(a * self.lo, self.lc, a * self.hi, self.hc)

    def meet(self, o):
        if self.lo > o.lo or (self.lo == o.lo and not self.lc):
            lo, lc = self.lo, self.lc
        else:
            lo, lc = o.lo, o.lc
        if self.hi < o.hi or (self.hi == o.hi and not self.hc):
            hi, hc = self.hi, self.hc
        else:
            hi, hc = o.hi, o.hc
        return Iv(lo, lc, hi, hc)

    def __repr__(self):
        return "%s%s,%s%s" % ("[" if self.lc else "(", self.lo, self.hi, "]" if self.hc else ")")


def preimage(rule, d, tie, lo_hint, hi_hint, step=Fr(1, 20)):
    """Exact preimage {x : d in rule(x)} within [lo_hint, hi_hint] as list of Iv,
    using the 1/20 breakpoint grid (all rule breakpoints are multiples of 1/20)."""
    a = max(Fr(0), (Fr(lo_hint) / step).__floor__() * step)
    b = (Fr(hi_hint) / step).__ceil__() * step
    pts = []
    x = a
    while x <= b:
        pts.append((x, d in rule(x, tie=tie), True))
        if x < b:
            m = x + step / 2
            pts.append((m, d in rule(m, tie=tie), False))
        x += step
    out, cur = [], None
    for i, (x, v, g) in enumerate(pts):
        if v and cur is None:
            cur = [x, g, x, g] if g else [x - step / 2, False, x, False]
        elif v:
            cur[2], cur[3] = x, g
        elif cur is not None:
            if not cur[3]:
                cur[2] = x
            out.append(Iv(*cur)); cur = None
    if cur is not None:
        out.append(Iv(*cur))
    return out


def gram_decl_values(maxg):
    return [Fr(i) for i in range(0, maxg + 1)]


def fat_decl_values(maxg):
    return [Fr(0)] + [Fr(i, 2) for i in range(1, 10)] + [Fr(i) for i in range(5, maxg + 1)]


CACHE = {}


def pre(rule_name, d, tie):
    key = (rule_name, d, tie)
    if key not in CACHE:
        rule = R.RULES[rule_name]
        CACHE[key] = preimage(rule, d, tie, max(0, d - 10), d + 10)
    return CACHE[key]


def possible_D(Ed, tie="up", maxP=80, maxC=120, maxF=40):
    """All (D, P_d, C_d, F_d) with a method-B-conformant composition."""
    Epre = pre("calories", Ed, tie)
    res = []
    for Fd in fat_decl_values(maxF):
        Fpre = pre("fat", Fd, tie)
        for Pd in gram_decl_values(maxP):
            base_pf = 4 * Pd + 9 * Fd
            if base_pf > Ed + 40:
                break
            Ppre = pre("protein", Pd, tie)
            for Cd in gram_decl_values(maxC):
                base = base_pf + 4 * Cd
                if base > Ed + 30:
                    break
                if base < Ed - 30:
                    continue
                Cpre = pre("carb", Cd, tie)
                ok = False
                for ip in Ppre:
                    for ic in Cpre:
                        for jf in Fpre:
                            S = ip.scale(4) + ic.scale(4) + jf.scale(9)
                            for ie in Epre:
                                if S.meet(ie).nonempty():
                                    ok = True
                if ok:
                    res.append((Ed - base, Pd, Cd, Fd))
    return res


def off_flag(E, computed, tol):
    if not (E > 13 or computed > 13):
        return False
    return computed < (1 - tol) * E - 5 or computed > (1 + tol) * E + 5


def main():
    table = {}
    extremes = []
    flagged_B = []
    Evals = [Fr(0)] + [Fr(5 * i) for i in range(1, 11)] + [Fr(10 * i) for i in range(6, 31)]
    for Ed in Evals:
        rs = possible_D(Ed)
        Ds = sorted({r[0] for r in rs})
        lo, hi = Ds[0], Ds[-1]
        wlo = next(r for r in rs if r[0] == lo)
        whi = next(r for r in rs if r[0] == hi)
        table[str(Ed)] = {"Dmin": str(lo), "Dmax": str(hi), "wit_min": [str(v) for v in wlo], "wit_max": [str(v) for v in whi]}
        for D, Pd, Cd, Fd in rs:
            comp = 4 * Pd + 4 * Cd + 9 * Fd
            for tol, tag in ((Fr(3, 10), "error"), (Fr(15, 100), "warning")):
                if off_flag(Ed, comp, tol):
                    flagged_B.append((tag, str(Ed), str(Pd), str(Cd), str(Fd), str(comp)))
        print("E_d=%4s  D in [%s, %s]   min-wit (D,P,C,F)=%s  max-wit=%s" % (Ed, lo, hi, [str(v) for v in wlo], [str(v) for v in whi]))
    err = [f for f in flagged_B if f[0] == "error"]
    warn = [f for f in flagged_B if f[0] == "warning"]
    print("method-B-conformant labels flagged by OFF (no fiber declared): errors=%d warnings=%d" % (len(err), len(warn)))
    print(" first errors:", err[:6])
    print(" first warnings:", warn[:6])
    json.dump({"table": table, "off_errors_B": err, "off_warnings_B": warn}, open("../work/calcheck.json", "w"), indent=1)


if __name__ == "__main__":
    main()
