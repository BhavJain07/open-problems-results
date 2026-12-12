"""Exact (Fraction / integer) implementation of the 40 CFR Part 50 design-value computations
needed for the witnesses, and the witnesses themselves.

Units: PM2.5 in tenths of ug/m3 (integers; App. N 3.0(b) truncates to 0.1), ozone in ppb
(= 0.001 ppm; App. U 3(a) truncates to 3 decimals in ppm).  All arithmetic is exact.
Run:  python3 -I witnesses.py  > ../work/witnesses.txt
"""
from fractions import Fraction as F
from math import floor, ceil

# ---------------------------------------------------------------- generic helpers
def rhu(x, q):
    """round half up to a multiple of q (App. N 4.3)"""
    return floor(F(x) / q + F(1, 2)) * q

def trunc(x, q):
    return floor(F(x) / q) * q

def kth_largest(vals, k):
    s = sorted(vals, reverse=True)
    return s[k - 1]

def table1_N(cn):
    """App. N Table 1 / App. S Table 1 as printed (row ranges)."""
    rows = [(1, 50, 1), (51, 100, 2), (101, 150, 3), (151, 200, 4), (201, 250, 5),
            (251, 300, 6), (301, 350, 7), (351, 366, 8)]
    for lo, hi, n in rows:
        if lo <= cn <= hi:
            return n
    raise ValueError(cn)

def table1_T(cn):
    rows = [(1, 100, 1), (101, 200, 2), (201, 300, 3), (301, 366, 4)]
    for lo, hi, n in rows:
        if lo <= cn <= hi:
            return n
    raise ValueError(cn)

# ---------------------------------------------------------------- PM2.5 (Appendix N)
def pm_day(hours, reading="AQS"):
    """24-h value from 24 hourly values (tenths, None = missing), App. N 3.0(c).
    Returns value in tenths or None (invalid).  For <18 hours the text says the day is valid
    if the zero-substituted average is >= 35.5 but does not say what the value is:
    reading 'AQS' (AQS data dictionary): sum/24;  reading 'avail': sum/n."""
    av = [h for h in hours if h is not None]
    n, s = len(av), sum(av)
    if n == 0:
        return None
    if n >= 18:
        return floor(F(s, n))                      # truncated to 0.1
    z = floor(F(s, 24))
    if z >= 355:
        return z if reading == "AQS" else floor(F(s, n))
    return None

def capture(cn, sched):
    """quarterly data capture rate, rounded to nearest integer (App. N def.)"""
    return rhu(F(100 * cn, sched), 1)

def p98(values, cn):
    return kth_largest(values, table1_N(cn))

def dv24(p98s):
    return rhu(sum(F(p, 10) for p in p98s) / len(p98s), 1)

def annual_mean(quarters):
    """quarters: list of 4 lists of daily values (tenths); Eq. 1-2."""
    qm = [F(sum(q), len(q)) / 10 for q in quarters if len(q) > 0]
    return sum(qm) / len(qm)

def dv_annual(means):
    return rhu(sum(means) / len(means), F(1, 10))

def section(t):
    print("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)

# ---- W1: raising one hourly concentration by 0.1 flips the 24-h NAAQS from violation to attainment
def W1():
    section("W1  App. N: +0.1 ug/m3 in ONE hour turns a 24-h violation (40) into attainment")
    sched = [90, 91, 92, 92]                      # daily continuous FEM, non-leap year
    # Year 1: 75 valid scheduled days per quarter -> cn = 300; six 80.0 days in Q1, rest 10.0
    base = [800] * 6 + [100] * 294
    dayD_before = [500] * 16 + [519] + [None] * 7  # 17 hours, sum 851.9 -> 851.9/24 = 35.49 -> 35.4
    dayD_after = [500] * 16 + [520] + [None] * 7   # 17 hours, sum 852.0 -> 35.5
    for reading in ("AQS", "avail"):
        vb = pm_day(dayD_before, reading); va = pm_day(dayD_after, reading)
        y1b = base + ([vb] if vb is not None else []); y1a = base + ([va] if va is not None else [])
        cnb, cna = len(y1b), len(y1a)
        caps = [capture(75, s) for s in sched]
        p_b, p_a = p98(y1b, cnb), p98(y1a, cna)
        y23 = 200                                  # complete years with P98 = 20.0
        d_b, d_a = dv24([p_b, y23, y23]), dv24([p_a, y23, y23])
        print(f"reading={reading}: day D value before={vb} after={va} (tenths); cn {cnb}->{cna};"
              f" rank {table1_N(cnb)}->{table1_N(cna)}; Q capture {caps} (Q4 after: {capture(76, 92)})")
        print(f"   P98(yr1) {F(p_b,10)} -> {F(p_a,10)};  DV {d_b} -> {d_a}  (level 35):"
              f" {'VIOLATION' if d_b > 35 else 'attain'} -> {'VIOLATION' if d_a > 35 else 'ATTAINMENT'}")
    # magnitude: largest possible drop from one creditable sample at the 300/301 boundary
    print("   general: crossing cn = 50j -> 50j+1 moves the rank from j to j+1, so one extra valid day"
          " can replace the j-th by the (j+1)-th highest value; the drop is unbounded in the data.")

# ---- W2: the 'incomplete year validated by its own exceedance' clause (4.1(b), 4.2(b))
def W2():
    section("W2  App. N 4.2(b)/4.1(b): an exceedance in an incomplete year validates an ATTAINING DV")
    # 24-hour: year 1 has Q1 capture 26% (max-substitution test barred: <50%)
    for p1 in (482, 350):
        p = [p1, 158, 328]
        d = dv24(p)
        yr1_valid = F(p1, 10) > 35  # 4.2(b) second sentence (P98 > level); DV <= 35 so DV-clause fails
        status = ("VALID, meets NAAQS" if (yr1_valid and d <= 35) else
                  "INVALID (no attainment, no violation)" if d <= 35 else "violation")
        print(f"   P98 = {[float(F(x,10)) for x in p]} -> DV {d}; yr1 valid via 4.2(b): {yr1_valid} -> {status}")
    print("   (first row = Lansing-Filley 2023-2025 as published; second row = same site with a"
          " cleaner 2023 (P98 35.0) -> the DV loses validity.)")
    for m1 in (F("10.968916797232"), F("8.9")):
        means = [m1, F("6.58952935651305"), F("7.8166746031746")]
        d = dv_annual(means)
        v = m1 > 9
        print(f"   annual means {[float(x) for x in means]} -> DV {float(d)}; yr1 valid via 4.1(b): {v} ->"
              f" {'VALID, meets 9.0' if v and d <= 9 else 'INVALID (undetermined)'}")

# ---- W3: maximum-quarterly-value test can LOWER the statistic (rank inflation)
def W3():
    section("W3  App. N 4.2(c): the 'maximum quarterly value' substitution can LOWER the 24-h statistic")
    sched = [90, 91, 92, 92]
    q = [[400] * 7 + [120] * 83, [120] * 91, [100] * 60, [120] * 92]   # Q3 deficient: 60/92 = 65%
    cn = sum(len(x) for x in q)
    vals = [v for x in q for v in x]
    caps = [capture(len(x), s) for x, s in zip(q, sched)]
    h = 150                    # highest Q3 value over the three years (15.0)
    p_actual = p98(vals, cn)
    filled = vals + [h] * (92 - 60)
    p_A = p98(filled, cn + 32)  # reading A: substituted days count in cn
    p_B = p98(filled, cn)       # reading B: rank from original cn
    print(f"   year 1: cn={cn} capture={caps}; P98 = {F(p_actual,10)} (rank {table1_N(cn)})")
    print(f"   TDV year 1 with 32 substituted 15.0 values: reading A (cn={cn+32}, rank {table1_N(cn+32)}) ="
          f" {F(p_A,10)};  reading B (rank {table1_N(cn)}) = {F(p_B,10)}")
    for y in ([340, 340], [200, 200]):
        d = dv24([p_actual] + y); tA = dv24([p_A] + y); tB = dv24([p_B] + y)
        print(f"   other years P98 {[F(v,10) for v in y]}: DV={d}  TDVmax(A)={tA}  TDVmax(B)={tB}")
    print("   with other years 34.0: DV 36 > 35 is VALID by 4.2(b) (DV > level) -> violation;"
          " the literal 4.2(c)(i) procedure gives TDVmax(A) = 28 <= 35 -> 'deemed to have been met'.")

# ---- W4: minimum-quarterly-value test can RAISE the annual statistic (empty quarter)
def W4():
    section("W4  App. N 4.1(c)(i): the 'minimum quarterly value' substitution can RAISE the annual DV")
    # year 1: Q1 empty (monitor down in the high season); Q2-Q4 complete
    y1 = [[], [60] * 91, [60] * 92, [60] * 92]
    m1 = annual_mean(y1)
    y2 = [[160] * 90, [70] * 91, [70] * 92, [80] * 92]
    y3 = [[160] * 90, [70] * 91, [70] * 92, [80] * 92]
    m2, m3 = annual_mean(y2), annual_mean(y3)
    dv = dv_annual([m1, m2, m3])
    low_q1 = min(y2[0] + y3[0])
    y1t = [[low_q1] * 11] + y1[1:]
    tdv = dv_annual([annual_mean(y1t), m2, m3])
    print(f"   annual means {float(m1)}, {float(m2)}, {float(m3)}; DV = {float(dv)} (<= 9.0)")
    print(f"   TDVmin (11 x lowest Q1 value {F(low_q1,10)} put into the empty Q1) = {float(tdv)} > 9.0")
    print("   -> heading of 4.1(c)(i) ('a DV that is above the level') not met, but the procedure"
          " text says 'deemed to have been violated'; reading 1: undetermined, reading 2: violation."
          " The max test is barred (Q1 capture 0% < 50%).")
    print(f"   30-day precondition: {len(y2[0]) + len(y3[0])} Q1 days available >= 30")

# ---- W5: order of rounding in 4.1(b) (real case St. Louis Park 2021)
def W5():
    section("W5  App. N 4.1(b): is the incomplete year's annual mean rounded before '> level'?")
    m = F("9.0469280167264")
    print(f"   St. Louis Park City Hall (AQS 27-053-2006) 2021 mean {float(m)}: unrounded > 9.0: {m > 9};"
          f" rounded {float(rhu(m, F(1,10)))} > 9.0: {rhu(m, F(1,10)) > 9}")
    means = [m, F("6.50536290322581"), F("9.72461740558292")]
    print(f"   2021-2023 DV = {float(dv_annual(means))}; EPA lists it VALID -> EPA compares unrounded.")
    print(f"   TDV rounding: TDVmax 9.04 -> rounded {float(rhu(F('9.04'),F(1,10)))} passes, unrounded fails.")

# ---------------------------------------------------------------- Ozone (Appendix U)
def o3_8h(hours24x2, start, reading="AQS"):
    """8-h average (ppb, truncated) starting at hour `start` of a 48-h window; App. U 3(b)."""
    w = hours24x2[start:start + 8]
    av = [h for h in w if h is not None]
    n, s = len(av), sum(av)
    if n >= 6:
        return floor(F(s, n))
    if s > 567:                       # zero-substituted average > level (0.070 after truncation)
        return floor(F(s, 8)) if reading == "AQS" else floor(F(s, n))
    return None

def o3_daymax(hours, nxt=None, reading="AQS"):
    """daily max over the 17 windows starting 7..23; App. U 3(c)-(d). Returns value or None."""
    hh = hours + (nxt if nxt else [None] * 24)
    avs = [o3_8h(hh, s, reading) for s in range(7, 24)]
    v = [a for a in avs if a is not None]
    if not v:
        return None
    mx = max(v)
    if len(v) >= 13 or mx > 70:
        return mx
    return None

def W6():
    section("W6  App. U: raising one hourly ozone value by 0.001 ppm turns 'no valid DV' into ATTAINMENT")
    S = 184
    sparse_b = [None] * 12 + [113, 113, 113, 114, 114] + [None] * 7   # sum 567
    sparse_a = [None] * 12 + [113, 113, 113, 114, 115] + [None] * 7   # sum 568
    for reading in ("AQS", "avail"):
        db, da = o3_daymax(sparse_b, reading=reading), o3_daymax(sparse_a, reading=reading)
        top = [68] * 4 + [60] * 133                  # 137 other valid days in year 3
        y3b = top + ([db] if db is not None else []); y3a = top + ([da] if da is not None else [])
        f4 = [66, 66]
        out = []
        for y3 in (y3b, y3a):
            dv = trunc(F(f4[0] + f4[1] + kth_largest(y3, 4), 3), 1)
            c3 = F(len(y3), S); avg = (2 + c3) / 3
            valid = dv > 70 or (avg >= F(9, 10) and min(F(1), c3) >= F(3, 4))
            out.append((dv, len(y3), float(c3), float(avg), valid))
        print(f"   reading={reading}: sparse-day max before={db} after={da}")
        for tag, (dv, nd, c3, avg, valid) in zip(("before", "after"), out):
            print(f"     {tag}: yr-3 valid days {nd}/{S} = {c3:.4f}; 3-yr avg {avg:.4f}; DV 0.0{dv} ppm ->"
                  f" {'VALID attainment' if valid and dv <= 70 else 'no valid DV' if dv <= 70 else 'violation'}")

def W7():
    section("W7  App. U: the value of an 8-h average with <=5 hours is undefined (divisor 8 or n)")
    sparse = [None] * 12 + [114] * 5 + [None] * 7           # sum 570 > 567
    for reading in ("AQS", "avail"):
        d = o3_daymax(sparse, reading=reading)
        y1 = [d] * 4 + [60] * 160
        f4 = kth_largest(y1, 4)
        dv = trunc(F(f4 + 65 + 65, 3), 1)
        print(f"   reading={reading}: sparse-day max {d}; yr-1 4th highest {f4}; DV 0.0{dv} ->"
              f" {'VIOLATION' if dv > 70 else 'attainment (complete record)'}")

# ---------------------------------------------------------------- NO2 / SO2
def W8():
    section("W8  App. S / App. T: strict 'below' vs '<=' at the level")
    print("   App. S 3.2(c)(ii)(A)-(B): validate if DV 'below' 100 and TDV 'below' 100; 3.2(c)(i),(iii): DV 'above' 100.")
    print("   -> an incomplete record with DV = 100 ppb (which MEETS the NAAQS, 3.2(a): <= 100) can never be"
          " validated by any test; e.g. P98 = 99.0, 100.5, 100.5 -> mean", float(F(990 + 1005 + 1005, 30)),
          "-> DV", rhu(F(990 + 1005 + 1005, 30), 1))
    print("   App. T 3.1(c)(ii)(A) 'results in a TDV that is below the level' vs (B) 'less than or equal to the level';"
          " TDV = 75 ppb: (A) fails, (B) passes. Same in 3.2(c)(ii) for the annual secondary (TDV = 10 ppb).")

# ---------------------------------------------------------------- rank table
def W9():
    section("W9  Rank tables vs. definitions")
    assert all(table1_N(n) == ceil(F(n, 50)) for n in range(1, 367))
    assert all(table1_T(n) == ceil(F(n, 100)) for n in range(1, 367))
    print("   App. N/S Table 1 == ceil(cn/50) and App. T Table 1 == ceil(cn/100) for every cn in 1..366")
    # literal App. N definition: smallest value below which no more than 98% of all values fall
    import random
    random.seed(1)
    bad = 0
    for n in range(1, 367):
        vals = random.sample(range(1, 10000), n)
        lit = min(v for v in vals if sum(1 for x in vals if x < v) <= F(98, 100) * n)
        rep1 = max(v for v in vals if sum(1 for x in vals if x < v) <= F(98, 100) * n)
        rep2 = min(v for v in vals if sum(1 for x in vals if x > v) < F(2, 100) * n)
        alt = kth_largest(vals, floor(F(2, 100) * n) + 1)
        tab = kth_largest(vals, table1_N(n))
        assert lit == min(vals) and rep1 == tab and rep2 == tab
        if alt != tab:
            bad += 1
    print("   literal definition ('smallest value below which no more than 98% fall') = the MINIMUM, for all n;")
    print("   'largest value below which <= 98% fall' = 'smallest value exceeded by < 2%' = Table 1, for all n;")
    print(f"   the common textbook rank floor(0.02n)+1 differs from Table 1 for {bad} of 366 sample sizes"
          " (exactly the multiples of 50: 50,100,...,350)")

# ---------------------------------------------------------------- strategic gaps (quantification)
def W10():
    section("W10  How far can selective non-sampling move the statistic while staying 'complete'?")
    for sched, label in (([90, 91, 92, 92], "daily, non-leap"), ([30, 31, 31, 30], "1-in-3"),
                         ([15, 15, 16, 15], "1-in-6")):
        mins = [next(c for c in range(s + 1) if capture(c, s) >= 75) for s in sched]
        drop = [s - m for s, m in zip(sched, mins)]
        cn_full, cn_min = sum(sched), sum(mins)
        k_full, k_min = table1_N(cn_full), table1_N(cn_min)
        print(f"   {label}: scheduled {sched}; min creditable for 75% {mins}; skippable {drop} (= {sum(drop)});"
              f" rank {k_full} (all) -> {k_min}; P98 can become the {sum(drop) + k_min}-th highest true day"
              f" instead of the {k_full}-th")
    print("   ozone (App. U 4(b)): with season S days, DV<=level needs >=90% on average and >=75% each year;"
          " skipping r_y top days per year (sum r_y <= 0.3S, each <= 0.25S) turns the 4th-highest into the"
          " (4+r_y)-th highest; e.g. S=184: up to 46 days in one year, 55 in total.")

if __name__ == "__main__":
    for w in (W1, W2, W3, W4, W5, W6, W7, W8, W9, W10):
        w()
