"""China, India, EU, UK, Singapore, Canada: coverage, rounding, implementation checks,
and the exact cross-system PM2.5 partition. Run: .venv/bin/python -I src/intl_audit.py"""
import os, sys, math, json
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aqi_exact import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = open(os.path.join(ROOT, "work", "intl_audit.txt"), "w")


def p(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.write(s + "\n")


# ================================================================ China
p("== China HJ 633 ==")
zero = [cn_iaqi(pol, 0, 2026) for pol in ("SO2_24h", "NO2_24h", "CO_24h", "O3_8h", "PM10", "PM25")]
p(f"  HJ 633-2026: all six daily concentrations 0 -> IAQIs {zero} -> AQI {max(zero)};"
  " clause 4.1.1 'range 1~500' and Table 1 '1~50' (HJ 633-2012 Table 2 said '0~50').")
low = {"SO2_24h": "0.5", "NO2_24h": "0.5", "CO_24h": "0.05", "O3_8h": "0.5", "PM10": "0.5", "PM25": "0.5"}
p(f"  with GB/T 8170 half-even rounding, the AQI is 0 exactly when every ug/m3 value <= 0.5 and CO <= 0.05"
  f" mg/m3: e.g. {low} -> {[cn_iaqi(k, v, 2026) for k, v in low.items()]}")
for pol in ("PM10", "PM25", "SO2_24h", "NO2_24h", "CO_24h", "O3_1h"):
    top = CN2026[pol][-1]
    p(f"  {pol:8s} above {top}: HJ 633-2026 gives no IAQI (only SO2 1-h and O3 8-h have saturation notes):"
      f" cn_iaqi({top + 1}) = {cn_iaqi(pol, top + 1, 2026)}")
# rounding interplay: concentration rounding (half-even) then ceil
for c in ("35.5", "36.5", "60.5", "75.5"):
    p(f"  PM2.5 {c}: rounds to {cn_round_conc('PM25', c)} -> IAQI {cn_iaqi('PM25', c)} ({cn_category(cn_iaqi('PM25', c))})")

# ================================================================ India
p("\n== India NAQI (CPCB) ==")
for pol, rows in IN_TABLE.items():
    over = []
    gaps = []
    for (a0, b0), (a1, b1) in zip(rows, rows[1:]):
        if b0 is not None and fr(a1) <= fr(b0):
            over.append(str(fr(a1)) if fr(a1) == fr(b0) else f"[{a1},{b0}]")
        elif b0 is not None and fr(a1) > fr(b0):
            gaps.append(f"({b0},{a1})")
    p(f"  {pol:5s} overlaps at {over or '-'}; open gaps {gaps or '-'}")
p("  -> a 24-h PM2.5 of 30.5 or 60.5 ug/m3 (two-decimal averages are what stations report) lies in no row;"
  " 250 lies in both 'Very poor' (121-250) and 'Severe' (250+).")
# calculator vs table
p("  CPCB 'AQI -Calculator.xls' (2015): knots at the upper limits (0->0, 30->50, 60->100, ...), not the table's 31->51:")
for pol, c in (("PM25", "31"), ("PM25", "45"), ("PM25", "91"), ("PM10", "101"), ("O3", "748"), ("O3", "749"),
               ("O3", "800")):
    x = cpcb_xls(pol, c)
    t = in_table_eq1(pol, c)
    p(f"    {pol} {c}: xls {x} = {float(x):.3f}  | table Eq.1 {('gap/open' if t is None else f'{float(t):.3f}')}")
d = cpcb_xls("O3", 749) - cpcb_xls("O3", 748)
p(f"  O3 'Severe' branch uses 400+(C-400)*100/539 (should be 748): jump of {float(d):.2f} index points"
  f" between 748 and 749 ug/m3; Very poor branch reaches {float(cpcb_xls('O3', 748)):.3f} > 400 at 748 (slope /539 for a 540-wide row)")
# largest xls-vs-table difference in index and category on a 0.5 grid
worst = (0, None)
catd = 0
tot = 0
for pol in ("PM25", "PM10", "NO2", "SO2", "O3", "NH3"):
    for c in grid(0, 1000, F(1, 2)):
        t = in_table_eq1(pol, c)
        if t is None:
            continue
        x = cpcb_xls(pol, c)
        tot += 1
        if abs(x - t) > worst[0]:
            worst = (abs(x - t), (pol, c, x, t))
        if in_category(round_half_up(x)) != in_category(round_half_up(t)):
            catd += 1
w = worst[1]
p(f"  max |xls - table Eq.1| over covered 0.5-grid points ({tot}): {float(worst[0]):.3f} at {w[0]} {w[1]}"
  f" (xls {float(w[2]):.2f}, table {float(w[3]):.2f}); category differs (half-up) at {catd} points")

# ================================================================ EU
p("\n== EU EAQI (ETC HE 2024/17 Table 5.2, revised; Table 1.1, old) ==")
for name, tab in (("revised", EU2024), ("old", EU_OLD)):
    for pol in tab:
        gaps = []
        rows = tab[pol]
        for (a0, b0), (a1, b1) in zip(rows, rows[1:]):
            if b0 is not None and a1 is not None and fr(a1) > fr(b0):
                gaps.append(f"({b0},{a1})")
        p(f"  {name:7s} {pol:5s} gaps for non-integer values: {', '.join(gaps)}")
p(f"  e.g. revised PM2.5 = 5.5 ug/m3: literal bands {eu_band_literal(EU2024, 'PM25', '5.5')};"
  f" 'upper-limit' reading -> {EU_CATS[eu_band_upper(EU2024, 'PM25', '5.5')]};"
  " 'lower-limit' reading (c < next lower limit) -> Good")
p("  The ETC report gives no rounding rule for concentrations; hourly values are reported with decimals.")

# ================================================================ UK
p("\n== UK DAQI (Defra) ==")
p("  Defra 2013: concentrations rounded to integers (tie rule not stated). Band changes that depend on the tie rule:")
for pol, ups in UK_DAQI.items():
    hits = []
    for u in ups:
        x = F(2 * u + 1, 2)  # u + 1/2
        a = uk_index(pol, x, round_half_up)
        b = uk_index(pol, x, round_half_even)
        c = uk_index(pol, x, round_half_down)
        if len({a, b, c}) > 1:
            tag = "BAND" if len({UK_BAND[a], UK_BAND[b], UK_BAND[c]}) > 1 else "index"
            hits.append(f"{float(x)}: up {a}/even {b}/down {c} {tag}")
    p(f"  {pol:5s} " + "; ".join(hits))

# ================================================================ Singapore
p("\n== Singapore PSI (NEA, 2014) ==")
for c in ("40", "12.5", "13", "55.5", "150.5"):
    s = sg_segmented("PM25", c)
    t = sg_table_eq1("PM25", c)
    p(f"  PM2.5 {c}: segmented (worked example) {float(s):.4f} -> {round_half_up(s)} | printed rows Eq.1 "
      f"{'gap' if t is None else f'{t} = {float(t):.4f} -> half-up {round_half_up(t)}, half-even {round_half_even(t)}'}")
p("  NEA example lists O3 sub-index as 45 and then uses 46 in max(83, 48, 46, 15, 46, -)")
p("  O3 8-h above 785 ug/m3: 'calculated using the 1-hour concentration' but no 1-h O3 breakpoints are given")

# ================================================================ Canada AQHI
p("\n== Canada AQHI (rigorous rational bounds on exp) ==")
for v, label in (((0, 9, 0), "clean air, 9 ppb O3"), ((53, 54, 9), "US App. G 'Good' maxima: NO2 53 ppb, O3 54 ppb, PM2.5 9.0"),
                 ((0, 0, 56), "PM2.5 56 ug/m3 alone (US 'Unhealthy')"), ((0, 0, 212), "PM2.5 212"), ((0, 0, 213), "PM2.5 213")):
    lo, hi = aqhi_bounds(*v)
    r_lo, r_hi = round_half_up(lo), round_half_up(hi)
    p(f"  {label}: {float(lo):.6f} <= AQHI_raw <= {float(hi):.6f} -> rounds to {r_lo if r_lo == r_hi else (r_lo, r_hi)}"
      f" ({aqhi_category(r_lo)})")
# PM-only threshold where AQHI rounds to 11 ('10+'): solve 1000/10.4*(e^{bc}-1) = 10.5
b = AQHI_BETA["PM25"]
c = math.log(1 + 10.5 * 10.4 / 1000) / float(b)
p(f"  PM-only AQHI reaches 10.5 ('10+') at PM2.5 ~ {c:.2f} ug/m3; reaches 3.5 (end of Low) at"
  f" {math.log(1 + 3.5 * 10.4 / 1000) / float(b):.2f}; 6.5 (end of Moderate) at {math.log(1 + 6.5 * 10.4 / 1000) / float(b):.2f}")

# ================================================================ Cross-system PM2.5 partition
p("\n== Cross-system categories for a constant PM2.5 level (all averaging windows equal) ==")


def cat_us(c): return us_category(us_index("PM25", c))
def cat_cn(c): return CN_CATS_EN[cn_category(cn_iaqi("PM25", c, 2026))] if cn_iaqi("PM25", c, 2026) is not None else "undefined"
def cat_in(c):
    x = cpcb_xls("PM25", c)
    for k, ub in enumerate([50, 100, 200, 300, 400]):
        if x <= ub:
            return IN_CATS[k]
    return "Severe"
def cat_eu(c): return EU_CATS[eu_band_upper(EU2024, "PM25", c)]
def cat_uk(c): return UK_BAND[uk_index("PM25", c)]
def cat_sg(c):
    s = sg_segmented("PM25", c)
    return "undefined" if s is None else sg_category(round_half_up(s))
def cat_ca(c):
    lo, hi = aqhi_bounds(0, 0, c)
    a, b = round_half_up(lo), round_half_up(hi)
    return aqhi_category(a) if aqhi_category(a) == aqhi_category(b) else "boundary"


SYS = [("US", cat_us), ("China", cat_cn), ("India", cat_in), ("EU", cat_eu), ("UK", cat_uk),
       ("Singapore", cat_sg), ("Canada(PM-only AQHI)", cat_ca)]
LEVEL = {  # ordinal severity 1..6 within each system
    "US": ["Good", "Moderate", "USG", "Unhealthy", "Very Unhealthy", "Hazardous"],
    "China": ["Excellent", "Good", "Light", "Moderate", "Heavy", "Severe"],
    "India": IN_CATS, "EU": EU_CATS, "UK": ["Low", "Moderate", "High", "Very High"],
    "Singapore": ["Good", "Moderate", "Unhealthy", "Very unhealthy", "Hazardous"],
    "Canada(PM-only AQHI)": ["Low", "Moderate", "High", "Very high"],
}
step = F(1, 20)
prev = None
start = F(0)
parts = []
c = F(0)
END = F(500)
while c <= END:
    t = tuple(f(c) for _, f in SYS)
    if t != prev:
        if prev is not None:
            parts.append((start, c - step, prev))
        start, prev = c, t
    c += step
parts.append((start, END, prev))
p("  interval (multiples of 0.05 ug/m3, endpoints inclusive) | " + " | ".join(n for n, _ in SYS))
for a, b, t in parts:
    p(f"  [{float(a):7.2f},{float(b):7.2f}] | " + " | ".join(t))
json.dump([(str(a), str(b), list(t)) for a, b, t in parts], open(os.path.join(ROOT, "work", "pm25_partition.json"), "w"))
p(f"  {len(parts)} cells")
# highlight
for c in (F(10), F(30), F(55), F(100), F(150)):
    p(f"  PM2.5 = {c}: " + "; ".join(f"{n}: {f(c)}" for n, f in SYS))
OUT.close()
