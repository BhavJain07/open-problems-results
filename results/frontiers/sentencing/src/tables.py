"""Sentencing Table (§5A1.1) and monetary tables (Amendment 838, 2026): exact audits.

Usage: python3 -I tables.py <Sentencing_Table.txt> <APPENDIX_C_Supplement.txt>
"""
import re
import sys
from fractions import Fraction as F

LIFE = 10**6  # sentinel for "life"


def parse_sentencing_table(path):
    rows = {}
    for ln in open(path, encoding="utf-8"):
        ln = ln.replace("Zone A", "").replace("Zone B", "").replace("Zone C", "").replace("Zone D", "")
        m = re.match(r"^\s*(\d+)\s+(.*)$", ln)
        if not m:
            continue
        L = int(m.group(1))
        cells = m.group(2).split()
        if len(cells) != 6:
            continue
        out = []
        for c in cells:
            if c == "life":
                out.append((LIFE, LIFE))
            else:
                a, b = c.split("–")
                out.append((int(a), LIFE if b == "life" else int(b)))
        rows[L] = out
    assert sorted(rows) == list(range(1, 44)), sorted(rows)
    return rows


def zone(lo):
    # §5C1.1 comment. (n.2–8): A min 0; B min 1..9; C min 10 or 12; D min >= 15
    if lo == 0:
        return "A"
    if 1 <= lo <= 9:
        return "B"
    if lo in (10, 12):
        return "C"
    if lo >= 15:
        return "D"
    return None  # undefined


def audit_table(T):
    res = {"rule994": [], "mono": [], "zone_undefined": [], "adjacent_overlap_fail": [],
           "tight994": [], "diag": []}
    for L in range(1, 44):
        for c in range(6):
            lo, hi = T[L][c]
            # 28 U.S.C. 994(b)(2): hi - lo <= max(6, lo/4), unless lo >= 360 (30 years) and hi = life
            if hi == LIFE:
                if lo < 360:
                    res["rule994"].append((L, c + 1, lo, hi))
            else:
                if F(hi - lo) > max(F(6), F(lo, 4)):
                    res["rule994"].append((L, c + 1, lo, hi))
                elif F(hi - lo) == max(F(6), F(lo, 4)) and lo >= 24:
                    res["tight994"].append((L, c + 1, lo, hi))
            if zone(lo) is None and lo != LIFE:
                res["zone_undefined"].append((L, c + 1, lo))
            if L < 43:
                lo2, hi2 = T[L + 1][c]
                if lo2 < lo or hi2 < hi:
                    res["mono"].append(("level", L, c + 1))
                if not (lo2 <= hi) and lo < 360:
                    res["adjacent_overlap_fail"].append((L, c + 1, (lo, hi), (lo2, hi2)))
            if c < 5:
                lo2, hi2 = T[L][c + 1]
                if lo2 < lo or hi2 < hi:
                    res["mono"].append(("chc", L, c + 1))
    # diagonal structure: is T[L][c] == T[L+k][c'] for the standard shift? record which shifts hold
    return res


def chc(points):
    # Sentencing Table column headings
    if points <= 1:
        return 1
    if points <= 3:
        return 2
    if points <= 6:
        return 3
    if points <= 9:
        return 4
    if points <= 12:
        return 5
    return 6


# ---------------------------------------------------------------- inflation audit (Amendment 838)
def round_rule(x, by=None):
    """Rounding rule stated in the Reason for Amendment 838 (and 791).
    `by` selects which amount determines the rounding band: the inflated amount x (default)
    or a supplied pre-adjustment amount. Ties are reported separately."""
    b = x if by is None else by
    if b > 100_000_000:
        m = 50_000_000
    elif b > 10_000_000:
        m = 5_000_000
    elif b > 1_000_000:
        m = 500_000
    elif b > 100_000:
        m = 50_000
    elif b > 10_000:
        m = 5_000
    elif b > 1_000:
        m = 500
    else:
        m = 50
    q = x / m
    fl = q.numerator // q.denominator
    frac = q - fl
    tie = frac == F(1, 2)
    r = fl + (1 if frac > F(1, 2) else 0)
    return r * m, tie


def parse_amendment_838(path):
    """Extract (old, new) monetary pairs from Amendment 838 by aligning struck/inserted tables."""
    t = open(path, encoding="utf-8").read()
    a = t.index("AMENDMENT 838")
    b = t.index("R EASON FOR A MENDMENT : This amendment makes adjustments to the monetary")
    s = t[a:b]
    return s


def money(s):
    return [int(x.replace(",", "")) for x in re.findall(r"\$([\d,]+)", s)]


def pairs_from_838(s):
    """Split the amendment into 'striking ... inserting' blocks and pair the dollar amounts."""
    pairs = []
    # blocks of the form: striking “...” and inserting “...”  (tables or sentences)
    pat = re.compile(r"striking(?: the following)?:?\s*“(.*?)”\s*;?\s*and inserting(?: the following)?:?\s*“(.*?)”",
                     re.S)
    for m in pat.finditer(s):
        old, new = money(m.group(1)), money(m.group(2))
        if len(old) == len(new) and old:
            pairs.extend(zip(old, new))
    return pairs


if __name__ == "__main__":
    T = parse_sentencing_table(sys.argv[1])
    r = audit_table(T)
    for k, v in r.items():
        print(k, len(v), v[:12])
    s = parse_amendment_838(sys.argv[2])
    pairs = pairs_from_838(s)
    uniq = sorted(set(pairs))
    print("monetary pairs extracted:", len(pairs), "distinct:", len(uniq))
    m = F(136, 100)
    bad = []
    for old, new in uniq:
        r1, tie = round_rule(F(old) * m)
        r2, tie2 = round_rule(F(old) * m, by=F(old))
        if r1 != new or tie:
            bad.append((old, new, "inflated-band->", int(r1), "tie" if tie else ""))
        if r2 != r1:
            print("  band-reading-sensitive:", old, "->", new, "| inflated-band", int(r1), "| original-band", int(r2))
    print("pairs not reproduced by the stated rule with multiplier 1.36:")
    for b in bad:
        print("  ", b)
    # range of multipliers consistent with every published pair under the stated rule
    lo, hi = F(1), F(2)
    feasible = []
    for k in range(12000, 15001):
        mm = F(k, 10000)
        if all(round_rule(F(o) * mm)[0] == n for o, n in uniq):
            feasible.append(mm)
    print("multipliers in [1.2,1.5] (step 1e-4) reproducing ALL pairs:", len(feasible),
          (float(feasible[0]), float(feasible[-1])) if feasible else None)
    ex = [p for p in uniq if p != (200, 300)]
    feas2 = [F(k, 10000) for k in range(12000, 15001)
             if all(round_rule(F(o) * F(k, 10000))[0] == n for o, n in ex)]
    print("... excluding 200->300:", len(feas2), (float(feas2[0]), float(feas2[-1])) if feas2 else None)
    def round100(x):
        if x <= 1000:
            q = x / 100
            fl = q.numerator // q.denominator
            return (fl + (1 if q - fl >= F(1, 2) else 0)) * 100
        return round_rule(x)[0]
    print("nearest-$100 variant reproduces all pairs at 1.36:",
          all(round100(F(o) * m) == n for o, n in uniq))
