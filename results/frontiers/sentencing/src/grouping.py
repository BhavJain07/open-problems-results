"""Multiple-count rules: 2025 Manual (§§3D1.2-3D1.4, unit system) vs 2026 Manual (§3D1.1, Amdt 840).

All arithmetic is in integers (half-units are counted in halves).
Usage: python3 -I grouping.py <Sentencing_Table.txt>
"""
import sys
import itertools
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tables import parse_sentencing_table, LIFE


# ------------------------------------------------------------------ 2025: §3D1.4
def half_units(levels):
    """Units x 2 for a list of Group offense levels (§3D1.4(a)-(c))."""
    top = max(levels)
    u = 0
    for L in levels:
        d = top - L
        u += 2 if d <= 4 else (1 if d <= 8 else 0)
    return u


def inc_old(u2):
    """§3D1.4 table, argument = units x 2."""
    if u2 <= 2:
        return 0          # 1 unit
    if u2 == 3:
        return 1          # 1 1/2
    if u2 == 4:
        return 2          # 2
    if u2 <= 6:
        return 3          # 2 1/2 - 3
    if u2 <= 10:
        return 4          # 3 1/2 - 5
    return 5              # more than 5


def combined_old(levels):
    return max(levels) + inc_old(half_units(levels))


# ------------------------------------------------------------------ 2026: §3D1.1(b)(2)
def inc_new(n):
    if n <= 1:
        return 0
    if n == 2:
        return 2
    if n == 3:
        return 3
    if n <= 5:
        return 4
    return 5


def combined_new_b(levels):
    """§3D1.1(b) for one set of counts under the same (b)-listed guideline, different victims/occasions."""
    return max(levels) + inc_new(len(levels))


def combined_new(b_sets, c_levels, a_levels=(), reading="R1"):
    """§3D1.1(d). b_sets: list of lists of count levels (one list per (b)-listed guideline).
    reading R1: (b)(2) counts only the counts in the same-guideline set (Reason for Amendment, Example B).
    reading R2': (b)(2) counts every count to which (b)(1) applies, across guidelines."""
    cands = list(c_levels) + list(a_levels)
    nb_total = sum(len(s) for s in b_sets)
    for s in b_sets:
        n = len(s) if reading == "R1" else nb_total
        cands.append(max(s) + inc_new(n))
    return max(cands)


# ------------------------------------------------------------------ searches
def search_old_pathologies(maxg=12, span=12):
    """Enumerate multisets of group levels relative to top (offsets 0..span) up to maxg groups."""
    best_add = (0, None)
    best_raise = (0, None)
    for g in range(1, maxg + 1):
        for offs in itertools.combinations_with_replacement(range(0, span + 1), g - 1):
            base = [100] + [100 - o for o in offs]
            c0 = combined_old(base)
            # P1: add one group at any level
            for newL in range(100 - span - 1, 100 + 14):
                c1 = combined_old(base + [newL])
                drop = c0 - c1
                if drop > best_add[0] or (drop == best_add[0] and best_add[1] and g < len(best_add[1][0])):
                    best_add = (drop, (sorted(base, reverse=True), newL, c0, c1))
            # P2: raise one group's level by k (k = 1..10)
            for i in range(len(base)):
                for k in range(1, 11):
                    lv = list(base)
                    lv[i] += k
                    c1 = combined_old(lv)
                    drop = c0 - c1
                    if drop > best_raise[0]:
                        best_raise = (drop, (sorted(base, reverse=True), i, k, c0, c1))
    return best_add, best_raise


def minimal_add_witness(target_drop):
    """Fewest groups achieving an add-a-count drop of target_drop levels."""
    for g in range(1, 14):
        for offs in itertools.combinations_with_replacement(range(0, 13), g - 1):
            base = [100] + [100 - o for o in offs]
            c0 = combined_old(base)
            for newL in range(87, 114):
                if c0 - combined_old(base + [newL]) >= target_drop:
                    return sorted(base, reverse=True), newL, c0, combined_old(base + [newL])
    return None


def minimal_raise_witness(target_drop):
    for g in range(1, 14):
        for offs in itertools.combinations_with_replacement(range(0, 13), g - 1):
            base = [100] + [100 - o for o in offs]
            c0 = combined_old(base)
            for i in range(g):
                for k in range(1, 11):
                    lv = list(base)
                    lv[i] += k
                    if c0 - combined_old(lv) >= target_drop:
                        return sorted(base, reverse=True), base[i], k, c0, combined_old(lv)
    return None


def old_vs_new_same_guideline(maxn=10, span=12):
    """All counts under one (b)-listed guideline, different victims: new - old."""
    lo, hi = 99, -99
    wit = {}
    for n in range(1, maxn + 1):
        for offs in itertools.combinations_with_replacement(range(0, span + 1), n - 1):
            lv = [100] + [100 - o for o in offs]
            d = combined_new_b(lv) - combined_old(lv)
            if d not in wit:
                wit[d] = sorted(lv, reverse=True)
            lo, hi = min(lo, d), max(hi, d)
    return lo, hi, wit


def old_vs_new_distinct_guidelines(maxn=10, span=12):
    """Each count under a different guideline (or (c)), each its own 2025 Group: new - old."""
    lo, hi = 99, -99
    wit = {}
    for n in range(1, maxn + 1):
        for offs in itertools.combinations_with_replacement(range(0, span + 1), n - 1):
            lv = [100] + [100 - o for o in offs]
            d = max(lv) - combined_old(lv)
            if d not in wit:
                wit[d] = sorted(lv, reverse=True)
            lo, hi = min(lo, d), max(hi, d)
    return lo, hi, wit


def rng(T, L, c):
    L = max(1, min(43, L))
    return T[L][c - 1]


def fmt(r):
    a, b = r
    f = lambda x: "life" if x == LIFE else str(x)
    return "%s-%s" % (f(a), f(b))


if __name__ == "__main__":
    T = parse_sentencing_table(sys.argv[1])
    print("== 2025 rule pathologies (relative levels, top = 100) ==")
    ba, br = search_old_pathologies(maxg=11, span=12)
    print("max drop when ADDING a group:", ba)
    print("max drop when RAISING one group's level:", br)
    for d in range(1, ba[0] + 1):
        print("  minimal add-witness drop>=%d:" % d, minimal_add_witness(d))
    for d in range(1, br[0] + 1):
        print("  minimal raise-witness drop>=%d:" % d, minimal_raise_witness(d))
    print("== 2026 vs 2025 ==")
    print("same (b) guideline, distinct victims: new-old in", old_vs_new_same_guideline()[:2])
    print("witnesses:", old_vs_new_same_guideline()[2])
    print("distinct guidelines (new rule = max only): new-old in", old_vs_new_distinct_guidelines()[:2])
    print("== Commission worked examples ==")
    ex1 = [22, 22, 22, 28]
    print("2025 Concluding Commentary Ex.1 (4 bank robberies 22,22,22,28): 2025 ->", combined_old(ex1),
          " 2026 §3D1.1(b) ->", combined_new_b(ex1))
    print("2025 §3D1.4 Background (15,10,10): ", combined_old([15, 10, 10]))
    for c in (1, 6):
        print("  CHC", c, "level 31", fmt(rng(T, 31, c)), "level 32", fmt(rng(T, 32, c)))
    print("== (b)(2) reading witness: 2 robberies (22,22) + 2 assaults (14,14), all distinct victims ==")
    print("R1:", combined_new([[22, 22], [14, 14]], []), " R2':", combined_new([[22, 22], [14, 14]], [], reading="R2'"))
    print("Example B check (two 2A2.4 counts + one 2B2.1 count in (c)), R1 / R2' / R2(all listed):")
    for L in (10, 12):
        print("  levels 2A2.4=%d,%d 2B2.1=12:" % (L, L), combined_new([[L, L]], [12]),
              combined_new([[L, L]], [12], reading="R2'"), max(L + inc_new(3), 12))
