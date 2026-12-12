"""Exact (rational) reference semantics for the AQI rules audited in this project.

Every number is a fractions.Fraction. Concentrations are given as decimal strings
or Fractions; nothing here touches binary floating point.

Sources (local copies in ../dl):
  US   40 CFR 58 App. G, Table 2 (89 FR 16403, 6 Mar 2024; eCFR 2026-12-01)
       + TAD EPA-403/B-26-003 (May 2026)
  CN   HJ 633-2012 Table 1, HJ 633-2026 Table 3 (clauses 4.2.2, 4.2.6)
  IN   CPCB National AQI, "About_AQI.pdf" table; CPCB "AQI -Calculator.xls" (2015)
  EU   ETC HE Report 2024/17, Table 1.1 (old) and Table 5.2 (final revised bands)
  UK   Defra DAQI tables (gov.uk, updated 13 Apr 2026) + Defra 2013 implementation note
  SG   NEA "Computation of the PSI" (Mar 2014)
  CA   AQHI formula of Stieb et al. (2008) (exp; handled with rigorous bounds)
"""
from fractions import Fraction as F
import math

Q = F


def fr(x):
    return x if isinstance(x, F) else F(str(x)) if not isinstance(x, int) else F(x)


# ---------------------------------------------------------------- rounding rules
def round_half_up(x):
    """nearest integer, ties toward +infinity (the TAD example 125.5 -> 126 is consistent)"""
    return math.floor(x + F(1, 2))


def round_half_even(x):
    fl = math.floor(x)
    d = x - fl
    if d < F(1, 2):
        return fl
    if d > F(1, 2):
        return fl + 1
    return fl if fl % 2 == 0 else fl + 1


def round_half_down(x):
    return math.ceil(x - F(1, 2))


def ceil_(x):
    return math.ceil(x)


def trunc_to(x, q):
    """truncate x >= 0 to a multiple of q (toward zero)"""
    n = x / q
    k = math.floor(n) if n >= 0 else math.ceil(n)
    return k * q


def is_tie(x):
    return (x - math.floor(x)) == F(1, 2)


# ---------------------------------------------------------------- US EPA (App. G 2024)
def _rows(spec):
    return [(fr(a), fr(b), F(i), F(j)) for a, b, i, j in spec]


US2024 = {
    # pollutant: (truncation quantum, rows, extrapolate_above_top)
    "O3_8h": (F(1, 1000), _rows([("0.000", "0.054", 0, 50), ("0.055", "0.070", 51, 100),
                                 ("0.071", "0.085", 101, 150), ("0.086", "0.105", 151, 200),
                                 ("0.106", "0.200", 201, 300)]), False),
    "O3_1h": (F(1, 1000), _rows([("0.125", "0.164", 101, 150), ("0.165", "0.204", 151, 200),
                                 ("0.205", "0.404", 201, 300), ("0.405", "0.604", 301, 500)]), True),
    "PM25": (F(1, 10), _rows([("0.0", "9.0", 0, 50), ("9.1", "35.4", 51, 100),
                              ("35.5", "55.4", 101, 150), ("55.5", "125.4", 151, 200),
                              ("125.5", "225.4", 201, 300), ("225.5", "325.4", 301, 500)]), True),
    "PM10": (F(1), _rows([("0", "54", 0, 50), ("55", "154", 51, 100), ("155", "254", 101, 150),
                          ("255", "354", 151, 200), ("355", "424", 201, 300),
                          ("425", "604", 301, 500)]), True),
    "CO": (F(1, 10), _rows([("0.0", "4.4", 0, 50), ("4.5", "9.4", 51, 100), ("9.5", "12.4", 101, 150),
                            ("12.5", "15.4", 151, 200), ("15.5", "30.4", 201, 300),
                            ("30.5", "50.4", 301, 500)]), True),
    "SO2_1h": (F(1), _rows([("0", "35", 0, 50), ("36", "75", 51, 100), ("76", "185", 101, 150),
                            ("186", "304", 151, 200)]), False),
    "SO2_24h": (F(1), _rows([("305", "604", 201, 300), ("605", "1004", 301, 500)]), True),
    "NO2": (F(1), _rows([("0", "53", 0, 50), ("54", "100", 51, 100), ("101", "360", 101, 150),
                         ("361", "649", 151, 200), ("650", "1249", 201, 300),
                         ("1250", "2049", 301, 500)]), True),
}

# pre-2024 (2015 ozone revision) values that changed in 2024, used for the AirNow
# SO2 24-hour check and for python-aqi EPA_2015.
US2015_SO2_24h = _rows([("305", "604", 201, 300), ("605", "804", 301, 400), ("805", "1004", 401, 500)])

US_CATS = [(0, 50, "Good"), (51, 100, "Moderate"), (101, 150, "USG"), (151, 200, "Unhealthy"),
           (201, 300, "Very Unhealthy"), (301, 10 ** 9, "Hazardous")]


def us_category(i):
    for lo, hi, name in US_CATS:
        if lo <= i <= hi:
            return name
    return None


def eq1(c, row):
    a, b, i, j = row
    return (j - i) / (b - a) * (c - a) + i


def us_raw(pol, c, table=None):
    """Exact Equation 1 value (unrounded) after truncation, or None if no row applies.
    Rows are searched in order; returns (value, row_index)."""
    q, rows, extra = (table or US2024)[pol]
    ct = trunc_to(fr(c), q)
    for k, r in enumerate(rows):
        if r[0] <= ct <= r[1]:
            return eq1(ct, r), k
    if extra and ct > rows[-1][1]:
        return eq1(ct, rows[-1]), len(rows) - 1
    return None, None


def us_index(pol, c, rounding=round_half_up, table=None):
    v, k = us_raw(pol, c, table)
    return None if v is None else rounding(v)


def us_so2(c1h, c24h=None, rounding=round_half_up):
    """TAD (May 2026) SO2 rule: 1-h max below 305 -> 1-h table; 24-h >= 305 -> 24-h rows;
    1-h >= 305 with 24-h < 305 (or unknown) -> 200."""
    c1 = trunc_to(fr(c1h), F(1))
    if c24h is not None and trunc_to(fr(c24h), F(1)) >= 305:
        return us_index("SO2_24h", c24h, rounding)
    if c1 < 305:
        return us_index("SO2_1h", c1, rounding)
    return 200


def grid(lo, hi, q):
    """all multiples of q in [lo, hi]"""
    k0 = math.ceil(fr(lo) / q)
    k1 = math.floor(fr(hi) / q)
    for k in range(k0, k1 + 1):
        yield k * q


# ---------------------------------------------------------------- China HJ 633
CN_IAQI = [0, 50, 100, 150, 200, 300, 400, 500]
CN2012 = {
    "SO2_24h": [0, 50, 150, 475, 800, 1600, 2100, 2620],
    "SO2_1h": [0, 150, 500, 650, 800],
    "NO2_24h": [0, 40, 80, 180, 280, 565, 750, 940],
    "NO2_1h": [0, 100, 200, 700, 1200, 2340, 3090, 3840],
    "CO_24h": [0, 2, 4, 14, 24, 36, 48, 60],
    "CO_1h": [0, 5, 10, 35, 60, 90, 120, 150],
    "O3_8h": [0, 100, 160, 215, 265, 800],
    "O3_1h": [0, 160, 200, 300, 400, 800, 1000, 1200],
    "PM10": [0, 50, 150, 250, 350, 420, 500, 600],
    "PM25": [0, 35, 75, 115, 150, 250, 350, 500],
}
CN2026 = dict(CN2012)
CN2026["PM10"] = [0, 50, 120, 250, 350, 420, 500, 600]
CN2026["PM25"] = [0, 35, 60, 115, 150, 250, 350, 500]
CN_CATS = [(0, 50, "优"), (51, 100, "良"), (101, 150, "轻度"), (151, 200, "中度"), (201, 300, "重度"),
           (301, 10 ** 9, "严重")]
CN_CATS_EN = {"优": "Excellent", "良": "Good", "轻度": "Light", "中度": "Moderate", "重度": "Heavy",
              "严重": "Severe"}


def cn_round_conc(pol, c, version=2026):
    """HJ 633-2026 4.2.2: ug/m3 to integers, CO (mg/m3) to 1 decimal, GB/T 8170 (half-even).
    HJ 633-2012 does not round concentrations (python-aqi reading; text is silent)."""
    c = fr(c)
    if version == 2012:
        return c
    q = F(1, 10) if pol.startswith("CO") else F(1)
    return round_half_even(c / q) * q


def cn_iaqi_raw(pol, c, version=2026):
    lim = (CN2026 if version == 2026 else CN2012)[pol]
    c = cn_round_conc(pol, c, version)
    if pol == "SO2_1h" and c > 800:
        return F(200) if version == 2026 else None   # 2026 note b; 2012 note: not computed
    if pol == "O3_8h" and c > 800:
        return F(300) if version == 2026 else None
    for k in range(len(lim) - 1):
        a, b = F(lim[k]), F(lim[k + 1])
        if a <= c <= b:
            i, j = F(CN_IAQI[k]), F(CN_IAQI[k + 1])
            return (j - i) / (b - a) * (c - a) + i
    return None  # above the table


def cn_iaqi(pol, c, version=2026):
    v = cn_iaqi_raw(pol, c, version)
    return None if v is None else math.ceil(v)


def cn_category(i):
    for lo, hi, n in CN_CATS:
        if lo <= i <= hi:
            return n
    return None


# ---------------------------------------------------------------- India NAQI (CPCB)
# published table (About_AQI.pdf): (lo, hi) per category, hi=None for open "x+"
IN_TABLE = {
    "PM10": [(0, 50), (51, 100), (101, 250), (251, 350), (351, 430), (430, None)],
    "PM25": [(0, 30), (31, 60), (61, 90), (91, 120), (121, 250), (250, None)],
    "NO2": [(0, 40), (41, 80), (81, 180), (181, 280), (281, 400), (400, None)],
    "O3": [(0, 50), (51, 100), (101, 168), (169, 208), (209, 748), (748, None)],
    "CO": [("0", "1.0"), ("1.1", "2.0"), ("2.1", "10"), ("10", "17"), ("17", "34"), ("34", None)],
    "SO2": [(0, 40), (41, 80), (81, 380), (381, 800), (801, 1600), (1600, None)],
    "NH3": [(0, 200), (201, 400), (401, 800), (801, 1200), (1200, 1800), (1800, None)],
    "Pb": [("0", "0.5"), ("0.5", "1.0"), ("1.1", "2.0"), ("2.1", "3.0"), ("3.1", "3.5"), ("3.5", None)],
}
IN_IDX = [(0, 50), (51, 100), (101, 200), (201, 300), (301, 400), (401, 500)]
IN_CATS = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]


def in_rows_containing(pol, c):
    c = fr(c)
    out = []
    for k, (a, b) in enumerate(IN_TABLE[pol]):
        a = fr(a)
        if c >= a and (b is None or c <= fr(b)):
            out.append(k)
    return out


# CPCB AQI -Calculator.xls (2015), transcribed formula by formula (cells D8..D20)
def cpcb_xls(pol, c):
    c = fr(c)
    if pol == "PM10":
        if c <= 50: return c
        if c <= 100: return c
        if c <= 250: return 100 + (c - 100) * 100 / F(150)
        if c <= 350: return 200 + c - 250
        if c <= 430: return 300 + (c - 350) * 100 / F(80)
        return 400 + (c - 430) * 100 / F(80)
    if pol == "PM25":
        if c <= 30: return c * 50 / F(30)
        if c <= 60: return 50 + (c - 30) * 50 / F(30)
        if c <= 90: return 100 + (c - 60) * 100 / F(30)
        if c <= 120: return 200 + (c - 90) * 100 / F(30)
        if c <= 250: return 300 + (c - 120) * 100 / F(130)
        return 400 + (c - 250) * 100 / F(130)
    if pol == "SO2":
        if c <= 40: return c * 50 / F(40)
        if c <= 80: return 50 + (c - 40) * 50 / F(40)
        if c <= 380: return 100 + (c - 80) * 100 / F(300)
        if c <= 800: return 200 + (c - 380) * 100 / F(420)
        if c <= 1600: return 300 + (c - 800) * 100 / F(800)
        return 400 + (c - 1600) * 100 / F(800)
    if pol == "NO2":
        if c <= 40: return c * 50 / F(40)
        if c <= 80: return 50 + (c - 40) * 50 / F(40)
        if c <= 180: return 100 + (c - 80) * 100 / F(100)
        if c <= 280: return 200 + (c - 180) * 100 / F(100)
        if c <= 400: return 300 + (c - 280) * 100 / F(120)
        return 400 + (c - 400) * 100 / F(120)
    if pol == "CO":
        if c <= 1: return c * 50
        if c <= 2: return 50 + (c - 1) * 50
        if c <= 10: return 100 + (c - 2) * 100 / F(8)
        if c <= 17: return 200 + (c - 10) * 100 / F(7)
        if c <= 34: return 300 + (c - 17) * 100 / F(17)
        return 400 + (c - 34) * 100 / F(17)
    if pol == "O3":
        if c <= 50: return c
        if c <= 100: return 50 + (c - 50)
        if c <= 168: return 100 + (c - 100) * 100 / F(68)
        if c <= 208: return 200 + (c - 168) * 100 / F(40)
        if c <= 748: return 300 + (c - 208) * 100 / F(539)
        return 400 + (c - 400) * 100 / F(539)          # sic: 400, not 748
    if pol == "NH3":
        if c <= 200: return c * 50 / F(200)
        if c <= 400: return 50 + (c - 200) * 50 / F(200)
        if c <= 800: return 100 + (c - 400) * 100 / F(400)
        if c <= 1200: return 200 + (c - 800) * 100 / F(400)
        if c <= 1800: return 300 + (c - 1200) * 100 / F(600)
        return 400 + (c - 1800) * 100 / F(600)
    raise KeyError(pol)


def in_table_eq1(pol, c):
    """US-style Equation 1 on the published CPCB table (the reading behind the
    About_AQI example '51 at 31, 100 at 60, 75 at 45'); None in a gap."""
    rows = in_rows_containing(pol, c)
    if not rows:
        return None
    k = rows[0]
    a, b = IN_TABLE[pol][k]
    a = fr(a)
    i, j = IN_IDX[k]
    if b is None:
        return None
    return F(j - i) / (fr(b) - a) * (fr(c) - a) + i


def in_category(i):
    for k, (lo, hi) in enumerate(IN_IDX):
        if lo <= i <= hi:
            return IN_CATS[k]
    return "Severe" if i > 500 else None


# ---------------------------------------------------------------- EU EAQI
EU_CATS = ["Good", "Fair", "Moderate", "Poor", "Very poor", "Extremely poor"]
EU2024 = {  # ETC HE 2024/17 Table 5.2, 1 h reference time, ug/m3, ">x" for the last band
    "PM25": [(0, 5), (6, 15), (16, 50), (51, 90), (91, 140), (141, None)],
    "PM10": [(0, 15), (16, 45), (46, 120), (121, 195), (196, 270), (271, None)],
    "O3": [(0, 60), (61, 100), (101, 120), (121, 160), (161, 180), (181, None)],
    "NO2": [(0, 10), (11, 25), (26, 60), (61, 100), (101, 150), (151, None)],
    "SO2": [(0, 20), (21, 40), (41, 125), (126, 190), (191, 275), (276, None)],
}
EU_OLD = {  # ETC HE 2024/17 Table 1.1 (index in force until 2024)
    "PM25": [(0, 10), (11, 20), (21, 25), (26, 50), (51, 75), (76, 800)],
    "PM10": [(0, 20), (21, 40), (41, 50), (51, 100), (101, 150), (151, 1200)],
    "NO2": [(0, 40), (41, 90), (91, 120), (121, 230), (231, 340), (341, 1000)],
    "O3": [(0, 50), (51, 100), (101, 130), (131, 240), (241, 380), (381, 800)],
    "SO2": [(0, 100), (101, 200), (201, 350), (351, 500), (501, 750), (751, 1250)],
}


def eu_band_literal(tab, pol, c):
    """bands containing c under the literal integer-range reading ('>140' = c > 140)."""
    c = fr(c)
    out = []
    rows = tab[pol]
    for k, (a, b) in enumerate(rows):
        if b is None:
            if c > rows[k - 1][1]:
                out.append(k)
        elif fr(a) <= c <= fr(b):
            out.append(k)
    return out


def eu_band_upper(tab, pol, c):
    """common implementation reading: band k if upper(k-1) < c <= upper(k)."""
    c = fr(c)
    rows = tab[pol]
    for k, (a, b) in enumerate(rows):
        if b is None or c <= fr(b):
            return k
    return None


# ---------------------------------------------------------------- UK DAQI
UK_DAQI = {  # upper limits of index 1..9, index 10 = above
    "PM25": [11, 23, 35, 41, 47, 53, 58, 64, 70],
    "PM10": [16, 33, 50, 58, 66, 75, 83, 91, 100],
    "NO2": [67, 134, 200, 267, 334, 400, 467, 534, 600],
    "O3": [33, 66, 100, 120, 140, 160, 187, 213, 240],
    "SO2": [88, 177, 266, 354, 443, 532, 710, 887, 1064],
}
UK_BAND = {1: "Low", 2: "Low", 3: "Low", 4: "Moderate", 5: "Moderate", 6: "Moderate", 7: "High",
           8: "High", 9: "High", 10: "Very High"}


def uk_index_int(pol, n):
    for k, u in enumerate(UK_DAQI[pol]):
        if n <= u:
            return k + 1
    return 10


def uk_index(pol, c, rounding=round_half_up):
    return uk_index_int(pol, rounding(fr(c)))


# ---------------------------------------------------------------- Singapore PSI
SG_PSI_TABLE = {  # NEA table rows (Good..401-500); PSI sub-index rows
    "PM25": [(0, 12), (13, 55), (56, 150), (151, 250), (251, 350), (351, 500)],
    "PM10": [(0, 50), (51, 150), (151, 350), (351, 420), (421, 500), (501, 600)],
}
SG_IDX = [(0, 50), (51, 100), (101, 200), (201, 300), (301, 400), (401, 500)]
SG_CATS = [(0, 50, "Good"), (51, 100, "Moderate"), (101, 200, "Unhealthy"), (201, 300, "Very unhealthy"),
           (301, 10 ** 9, "Hazardous")]


def sg_segmented(pol, c):
    """the NEA text's 'segmented linear function joining breakpoints (X_j, I_j)', as used in
    its worked example (12 -> 50, 55 -> 100): knots at the upper concentrations."""
    knots_c = [0] + [b for a, b in SG_PSI_TABLE[pol]]
    knots_i = [0, 50, 100, 200, 300, 400, 500]
    c = fr(c)
    for k in range(len(knots_c) - 1):
        a, b = F(knots_c[k]), F(knots_c[k + 1])
        if a <= c <= b:
            return F(knots_i[k + 1] - knots_i[k]) / (b - a) * (c - a) + knots_i[k]
    return None


def sg_table_eq1(pol, c):
    """US-style reading of the printed rows 13-55 -> 51-100 (gaps between integer rows)."""
    c = fr(c)
    for k, (a, b) in enumerate(SG_PSI_TABLE[pol]):
        if a <= c <= b:
            i, j = SG_IDX[k]
            return F(j - i) / (b - a) * (c - a) + i
    return None


def sg_category(i):
    for lo, hi, n in SG_CATS:
        if lo <= i <= hi:
            return n
    return None


# ---------------------------------------------------------------- Canada AQHI (rigorous bounds)
AQHI_BETA = {"NO2": F(871, 10 ** 6), "O3": F(537, 10 ** 6), "PM25": F(487, 10 ** 6)}


def expm1_bounds(x, terms=12):
    """rigorous rational bounds lo <= e^x - 1 <= hi for 0 <= x <= 1/2 (Taylor + remainder)."""
    x = fr(x)
    assert 0 <= x <= F(1, 2)
    s = F(0)
    t = F(1)
    for n in range(1, terms + 1):
        t = t * x / n
        s += t
    # remainder <= x^(N+1)/(N+1)! * e^x <= 2 * next term
    rem = 2 * t * x / (terms + 1)
    return s, s + rem


def aqhi_bounds(no2_ppb, o3_ppb, pm25):
    lo = hi = F(0)
    for pol, c in (("NO2", no2_ppb), ("O3", o3_ppb), ("PM25", pm25)):
        a, b = expm1_bounds(AQHI_BETA[pol] * fr(c))
        lo += a
        hi += b
    k = F(1000) / F(104, 10)
    return k * lo, k * hi


def aqhi_category(n):
    if n <= 3:
        return "Low"
    if n <= 6:
        return "Moderate"
    if n <= 10:
        return "High"
    return "Very high"
