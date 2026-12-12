"""Collect every witness with its offense levels and guideline ranges (months), exact arithmetic.
Usage: python3 -I witnesses.py <Sentencing_Table.txt> <CHAPTER_2_D.txt> <out.json>
"""
import os
import sys
import json
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tables import parse_sentencing_table, LIFE
from dqt import parse_dqt, audit, CDW
from grouping import combined_old, combined_new_b, combined_new, inc_new


def lvl_cdw(subs, g):
    return next(L for (L, lo, hi) in subs["Converted Drug Weight"] if g >= lo and (hi is None or g < hi))


def lvl_single(subs, s, q):
    return next(L for (L, lo, hi) in subs[s] if q >= lo and (hi is None or q < hi))


def ranges(T, L):
    L = max(1, min(43, L))
    return ["%d-%s" % (a, "life" if b == LIFE else b) if a != LIFE else "life" for (a, b) in T[L]]


def drop_months(T, L0, L1):
    return [T[L0][c][0] - T[L1][c][0] for c in range(6)]


def cdw_caps(s3_units, s4_units, s5_units, reading):
    """Schedule III/IV/V caps, Note 8(B) and the provisos to Note 8(D).
    reading 'text'   : V <= 2.49 kg; IV+V combined <= 9.99 kg; III+IV+V <= 79.99 kg
    reading 'example': V <= 2.49 kg; IV alone <= 9.99 kg; III+IV+V <= 79.99 kg (Note 8(C)(iv))"""
    g3 = F(s3_units)
    g4 = F(s4_units, 16)
    g5 = min(F(s5_units * 625, 100000), F(2490))
    if reading == "text":
        g45 = min(g4 + g5, F(9990))
    else:
        g45 = min(g4, F(9990)) + g5
    return min(g3 + g45, F(79990))


if __name__ == "__main__":
    T = parse_sentencing_table(sys.argv[1])
    table = parse_dqt(open(sys.argv[2], encoding="utf-8").read())
    _, subs = audit(table)
    out = {}

    # ---- D1: crack + small amount of a second drug
    rows = []
    for (L, lo, hi) in subs["Cocaine Base"]:
        if lo == 0:
            continue
        T_cdw = next(clo for (LL, clo, chi) in subs["Converted Drug Weight"] if LL == L)
        slack = T_cdw - lo * 3571          # grams CDW that can be added without reaching level L
        window_hi = T_cdw / 3571           # crack amounts in [lo, window_hi) are affected
        alone = lvl_single(subs, "Cocaine Base", lo)
        # add 1 g heroin (1 kg CDW) when slack > 1000, else 1 g marihuana
        add = F(1000) if slack > 1000 else F(1)
        comb = lvl_cdw(subs, lo * 3571 + add)
        rows.append(dict(crack_g=str(lo), level_alone=alone, cdw_alone=str(lo * 3571),
                         cdw_threshold=str(T_cdw), slack_g_cdw=str(slack),
                         affected_crack_window_g=[str(lo), "%.4f" % float(window_hi)],
                         added=("1 g heroin" if add == 1000 else "1 g marihuana"),
                         level_combined=comb, min_drop_months_by_CHC=drop_months(T, alone, comb)))
    out["D1_crack_combination"] = rows

    # ---- D2: flunitrazepam
    out["D2_flunitrazepam"] = []
    for u in (312, 156):
        alone = lvl_single(subs, "Flunitrazepam", F(u))
        comb = lvl_cdw(subs, F(u) * 16 + F(100, 16))   # + 100 Schedule IV tablets = 6.25 g CDW
        out["D2_flunitrazepam"].append(dict(units=u, alone=alone, plus_100_schedIV_tablets=comb,
                                            cdw=str(F(u) * 16 + F(100, 16))))
    # ---- D3: hashish / hashish oil boundary between levels 14 and 16
    out["D3_hashish"] = dict(
        hashish_4500g_alone=lvl_single(subs, "Hashish", F(4500)),
        hashish_4500g_as_cdw=lvl_cdw(subs, F(4500) * 5),
        marihuana_22500g=lvl_single(subs, "Marihuana", F(22500)),
        hashish_oil_450g_alone=lvl_single(subs, "Hashish Oil", F(450)),
        hashish_oil_450g_as_cdw=lvl_cdw(subs, F(450) * 50),
        ranges_14=ranges(T, 14), ranges_16=ranges(T, 16))
    # ---- D4: Schedule IV/V cap readings
    w = []
    for (s3, s4, s5) in [(0, 160000, 400000), (50000, 160000, 400000), (76000, 200000, 600000)]:
        t = cdw_caps(s3, s4, s5, "text")
        e = cdw_caps(s3, s4, s5, "example")
        w.append(dict(sched3_units=s3, sched4_units=s4, sched5_units=s5, cdw_text_g=str(t),
                      cdw_example_g=str(e), level_text=lvl_cdw(subs, t), level_example=lvl_cdw(subs, e)))
    out["D4_cdw_caps"] = w
    out["D4_example_iv_intermediate"] = dict(published="88.48 kg", text_reading_kg=str((F(76000) + F(9990)) / 1000))

    # ---- G: grouping
    g = {}
    base, raised = [30] + [22] * 9, [31] + [22] * 9
    g["G1_raise_top"] = dict(groups=base, combined_2025=combined_old(base),
                             raised=raised, combined_2025_raised=combined_old(raised),
                             ranges_before=ranges(T, combined_old(base)), ranges_after=ranges(T, combined_old(raised)),
                             min_drop_months=drop_months(T, combined_old(base), combined_old(raised)),
                             combined_2026_before=combined_new_b(base), combined_2026_after=combined_new_b(raised))
    base = [30] + [22] * 9
    g["G2_add_count"] = dict(groups=base, added=31, before=combined_old(base), after=combined_old(base + [31]),
                             min_drop_months=drop_months(T, combined_old(base), combined_old(base + [31])))
    base = [30] + [22] * 5
    g["G2_add_count_min"] = dict(groups=base, added=31, before=combined_old(base), after=combined_old(base + [31]),
                                 min_drop_months=drop_months(T, combined_old(base), combined_old(base + [31])))
    g["G3_example1"] = dict(levels=[22, 22, 22, 28], y2025=combined_old([22, 22, 22, 28]),
                            y2026=combined_new_b([22, 22, 22, 28]),
                            r2025=ranges(T, 31), r2026=ranges(T, 32))
    g["G4_new_harsher_max"] = dict(levels=[30] + [21] * 5, y2025=combined_old([30] + [21] * 5),
                                   y2026=combined_new_b([30] + [21] * 5),
                                   min_diff_months=drop_months(T, 35, 30))
    g["G5_new_lenient_max"] = dict(levels_distinct_guidelines=[22] * 6, y2025=combined_old([22] * 6), y2026=22,
                                   min_diff_months=drop_months(T, 27, 22))
    g["G6_b2_reading"] = dict(robbery=[22, 22], assault=[14, 14], R1=combined_new([[22, 22], [14, 14]], []),
                              R2p=combined_new([[22, 22], [14, 14]], [], reading="R2'"),
                              min_diff_months=drop_months(T, 26, 24))
    g["G7_same_occasion_counting"] = dict(counts="robbery V1 (occasion 1), conspiracy V1 (occasion 1), robbery V2; all level 22",
                                          count_all=22 + inc_new(3), count_distinct=22 + inc_new(2),
                                          min_diff_months=drop_months(T, 25, 24))
    out["grouping"] = g
    # ---- acceptance / zero-point ordering (determinate by §1B1.1(a)(5)-(6)), shown for reference
    def acc(L):
        return L - 3 if L >= 16 else L - 2
    out["acceptance_plateau"] = {L: acc(L) for L in range(12, 20)}
    out["order_if_4C1_before_3E1_level17"] = dict(manual_order=acc(17) - 2, reversed=(17 - 2) - 2)
    json.dump(out, open(sys.argv[3], "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
