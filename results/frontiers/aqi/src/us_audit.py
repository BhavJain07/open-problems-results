"""US AQI (40 CFR 58 App. G, 2024) exact audit + AirNow calculator (conc-aqi.js) comparison.
Run: python -I src/us_audit.py  (from the project root). Writes work/us_audit.txt and
work/airnow_js_divergences.tsv."""
import os, sys, subprocess, math, json
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aqi_exact import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = open(os.path.join(ROOT, "work", "us_audit.txt"), "w")


def p(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.write(s + "\n")


def dec(x, q):
    """format Fraction x (multiple of q) as decimal string"""
    nd = {F(1): 0, F(1, 10): 1, F(1, 100): 2, F(1, 1000): 3}[q]
    if nd == 0:
        return str(int(x))
    s = f"{x.numerator * 10 ** nd // x.denominator:0{nd + 1}d}"
    return s[:-nd] + "." + s[-nd:]


RANGES = {"O3_8h": ("0", "0.250"), "O3_1h": ("0", "0.800"), "PM25": ("0", "600"), "PM10": ("0", "800"),
          "CO": ("0", "70"), "SO2_1h": ("0", "304"), "SO2_24h": ("305", "1300"), "NO2": ("0", "3000")}

# ------------------------------------------------------------------ 1. structure
p("== 1. Table 2 structure (contiguity on the truncation grid) ==")
for pol, (q, rows, extra) in US2024.items():
    probs = []
    for r0, r1 in zip(rows, rows[1:]):
        if r1[0] != r0[1] + q:
            probs.append(f"BP gap/overlap {r0[1]}->{r1[0]}")
        if r1[2] != r0[3] + 1:
            probs.append(f"I gap {r0[3]}->{r1[2]}")
    for r in rows:
        if not (r[0] < r[1] and r[2] < r[3]):
            probs.append(f"bad row {r}")
    p(f"  {pol:8s} q={q} rows={len(rows)} lowest={rows[0][0]} top={rows[-1][1]} "
      f"extrapolate={extra} :: {'OK' if not probs else probs}")

# ------------------------------------------------------------------ 2. grid sweep
p("\n== 2. Grid sweep: coverage, monotonicity, ties ==")
ties = {}
summary = {}
for pol, (q, rows, extra) in US2024.items():
    lo, hi = RANGES[pol]
    prev = None
    nonmono = []
    uncovered = []
    tl = []
    n = 0
    for c in grid(fr(lo), fr(hi), q):
        n += 1
        v, k = us_raw(pol, c)
        if v is None:
            uncovered.append(c)
            continue
        i = round_half_up(v)
        if prev is not None and i < prev[1]:
            nonmono.append((prev[0], c))
        prev = (c, i)
        if is_tie(v):
            tl.append(c)
    ties[pol] = tl
    unc = (f"{len(uncovered)} uncovered grid points" +
           (f" ({dec(uncovered[0], q)}..{dec(uncovered[-1], q)})" if uncovered else ""))
    summary[pol] = dict(n=n, ties=len(tl), uncovered=len(uncovered), nonmono=len(nonmono))
    p(f"  {pol:8s} grid points {n:6d}; {unc}; non-monotone steps {len(nonmono)}; "
      f"exact .5 ties {len(tl)}" + (f" e.g. {[dec(t, q) for t in tl[:6]]}" if tl else ""))
    # half-even vs half-up
    diff = [t for t in tl if round_half_even(us_raw(pol, t)[0]) != round_half_up(us_raw(pol, t)[0])]
    p(f"           half-up vs half-even differ at {len(diff)} points; category never differs: "
      f"{all(us_category(round_half_even(us_raw(pol, t)[0])) == us_category(round_half_up(us_raw(pol, t)[0])) for t in tl)}")

p("\n  Theorem (structural): within row [BPlo,BPhi]->[Ilo,Ihi] with integer Ilo<Ihi, any rounding of a"
  " value in [Ilo,Ihi] stays in [Ilo,Ihi]; rows coincide with categories, so the tie rule can change"
  " the reported number but never the category.")

# untruncated reading
p("\n== 3. Untruncated reading: open gaps between rows ==")
for pol, (q, rows, extra) in US2024.items():
    gaps = [(r0[1], r1[0]) for r0, r1 in zip(rows, rows[1:])]
    p(f"  {pol:8s} " + ", ".join(f"({a},{b})" for a, b in gaps))
p("  (an implementation that skips the truncation step finds no row for e.g. PM2.5 = 9.05,"
  " O3 = 0.0545 ppm, CO = 4.45 ppm.)")

# ------------------------------------------------------------------ 4. official worked examples
p("\n== 4. Worked examples in the official texts ==")
cfr = [("PM10", "210", 128), ("O3_1h", "0.156", 140), ("O3_8h", "0.130", 206)]
for pol, c, stated in cfr:
    v, k = us_raw(pol, c)
    p(f"  CFR App.G 3.4.d  {pol} {c}: Eq.1 with Table 2 = {v} = {float(v):.4f} -> {round_half_up(v)}"
      f" ; CFR states {stated}  {'OK' if round_half_up(v) == stated else 'MISMATCH'}")
old = (F(201) + F(99) / (F("0.374") - F("0.116")) * (F("0.130") - F("0.116")))
p(f"  CFR Equation 4 uses 0.116/0.374 (the pre-2015, 2008 8-h O3 row 201-300): value {old} ="
  f" {float(old):.4f} -> {round_half_up(old)}")
p(f"  Max of the example with current Table 2: {max(round_half_up(us_raw(a, b)[0]) for a, b, _ in cfr)}"
  f" (CFR: 206); category {us_category(226)} either way")
tad = [("O3_8h", "0.078", 126), ("PM25", "35.9", 102), ("CO", "8.4", 90), ("O3_1h", "0.162", 148),
       ("O3_8h", "0.07853333", 126)]
for pol, c, stated in tad:
    v, k = us_raw(pol, c)
    r = round_half_up(v)
    p(f"  TAD 2018/2024/2026 {pol} {c}: Eq.1 = {v} = {float(v):.5f} -> {r} ; TAD states {stated}"
      f"  {'OK' if r == stated else 'MISMATCH'}" + ("  [exact tie]" if is_tie(v) else ""))
p("  TAD 0.162 ppm 1-h example: 148 would need value >= 147.5, i.e. c >= "
  f"{float(F('0.125') + (F(147.5) - 101) * F('0.039') / 49):.6f} ppm")

# SO2 footnote 3 vs table
v, k = us_raw("SO2_1h", "304")
p(f"\n  SO2 1-h 304 ppb -> Eq.1 = {v}: the 1-h table itself yields AQI 200, while footnote 3 says"
  " 'AQI values of 200 or greater are calculated with 24-hour SO2'.")

# ------------------------------------------------------------------ 5. AirNow calculator
p("\n== 5. AirNow concentration->AQI calculator (airnow.gov/sites/default/files/custom-js/conc-aqi.js) ==")
JS = os.path.join(ROOT, "dl", "airnow", "conc-aqi.js")
HARN = os.path.join(ROOT, "src", "airnow_harness.js")
cases = []   # (func, input, pol, conc as Fraction in regulation units)
for c in grid(0, 650, F(1, 10)):
    cases.append(("AQIPM25", dec(c, F(1, 10)), "PM25", c))
for c in grid(0, 100, F(1, 100)):
    cases.append(("AQIPM25", dec(c, F(1, 100)), "PM25", c))
for c in grid(0, 900, F(1)):
    cases.append(("AQIPM10", dec(c, F(1)), "PM10", c))
for c in grid(0, 80, F(1, 10)):
    cases.append(("AQICO", dec(c, F(1, 10)), "CO", c))
for c in grid(0, 20, F(1, 100)):
    cases.append(("AQICO", dec(c, F(1, 100)), "CO", c))
for c in grid(0, 1300, F(1)):
    cases.append(("AQISO21hr", dec(c, F(1)), "SO2_1h", c))
    cases.append(("AQISO224hr", dec(c, F(1)), "SO2_24h", c))
for c in grid(0, 700, F(1)):        # ppb inputs
    cases.append(("AQIOzone8hr", dec(c, F(1)), "O3_8h", c / 1000))
    cases.append(("AQIOzone1hr", dec(c, F(1)), "O3_1h", c / 1000))
for c in grid(0, 3000, F(1)):
    cases.append(("AQINO2", dec(c, F(1)), "NO2", c))

inp = "\n".join(f"{f}\t{x}" for f, x, _, _ in cases) + "\n"
res = subprocess.run(["node", HARN, JS], input=inp, capture_output=True, text=True, check=True)
lines = res.stdout.strip().split("\n")
assert len(lines) == len(cases), (len(lines), len(cases))


def reg_value(pol, c):
    """regulation/TAD value: int, or a string reason when no number is defined"""
    if pol == "SO2_1h":
        if c >= 305:
            return 200            # TAD: 1-h >= 305 with 24-h < 305 -> 200 (cannot tell from 1-h alone)
        return us_index(pol, c)
    if pol == "SO2_24h":
        if trunc_to(c, F(1)) < 305:
            return "n/a(<305: use 1-h)"
        return us_index(pol, c)
    if pol == "O3_1h" and trunc_to(c, F(1, 1000)) < F("0.125"):
        return "n/a(<0.125)"
    if pol == "O3_8h" and trunc_to(c, F(1, 1000)) > F("0.200"):
        return "n/a(>0.200: use 1-h)"
    return us_index(pol, c)


div = []
classes = {}
for (f, x, pol, c), ln in zip(cases, lines):
    _, _, r, cat = ln.split("\t")
    reg = reg_value(pol, c)
    js = int(r) if r.lstrip("-").isdigit() else r
    if js == reg:
        continue
    if isinstance(reg, str) and isinstance(js, str):
        continue  # both decline
    raw = us_raw(pol, c)[0] if not isinstance(reg, str) else None
    reason = "?"
    if isinstance(reg, int) and isinstance(js, int):
        if raw is not None and is_tie(raw) and js == reg - 1:
            reason = "float: exact .5 tie computed below .5 (Math.round)"
        elif f == "AQISO224hr" and c >= 605:
            reason = "SO2 24-h: pre-2024 rows 605-804/805-1004 (301-400/401-500)"
        elif f in ("AQIPM25", "AQICO") and trunc_to(c, F(1, 10)) != c:
            reason = "input with 2 decimals (truncation)"
        else:
            reason = "other numeric"
        if f in ("AQIPM25", "AQICO") and reason == "other numeric":
            # check float truncation floor(10*x)/10
            xf = float(x)
            if math.floor(10 * xf) != math.floor(10 * c):
                reason = "float: floor(10*x) truncates k/10 to (k-1)/10"
    elif isinstance(reg, int):
        reason = f"calculator gives '{js}' where regulation defines {reg}"
    else:
        reason = f"calculator gives {js} where regulation gives '{reg}'"
    catdiff = isinstance(reg, int) and isinstance(js, int) and us_category(reg) != us_category(js)
    div.append((f, x, str(reg), str(js), reason, catdiff))
    classes.setdefault((f, reason), []).append((x, reg, js, catdiff))

with open(os.path.join(ROOT, "work", "airnow_js_divergences.tsv"), "w") as fh:
    fh.write("function\tinput\tregulation\tairnow_js\treason\tcategory_differs\n")
    for d in div:
        fh.write("\t".join(map(str, d)) + "\n")
p(f"  inputs tested: {len(cases)}; divergences: {len(div)}")
for (f, reason), lst in sorted(classes.items()):
    ncat = sum(1 for t in lst if t[3])
    ex = ", ".join(f"{x}->{js} (reg {reg})" for x, reg, js, _ in lst[:4])
    p(f"  {f:12s} {len(lst):5d}  {reason}; category flips {ncat}; e.g. {ex}")

# float tie detail with exact IEEE values
p("\n  Exact-tie points (regulation value k+1/2) where AirNow's double arithmetic lands below k+1/2:")
for pol, f in (("O3_8h", "AQIOzone8hr"), ("PM25", "AQIPM25"), ("CO", "AQICO"), ("O3_1h", "AQIOzone1hr"),
               ("PM10", "AQIPM10"), ("NO2", "AQINO2"), ("SO2_1h", "AQISO21hr")):
    lst = [t for t in classes.get((f, "float: exact .5 tie computed below .5 (Math.round)"), [])]
    p(f"    {pol:7s} ties on grid {len(ties[pol]):4d}; rounded down by float {len(lst):4d}"
      + (f"; e.g. {[t[0] for t in lst[:8]]}" if lst else ""))
json.dump({k: [str(x) for x in v] for k, v in ties.items()}, open(os.path.join(ROOT, "work", "us_ties.json"), "w"))
OUT.close()
