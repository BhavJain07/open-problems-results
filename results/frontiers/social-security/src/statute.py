"""Exact-arithmetic model of the post-1978 PIA computation (42 U.S.C. 415(a),(b),(g),(i); 402(q),(w); 403(a)).

All money is handled as fractions.Fraction (exact rationals); rounding happens only where the
statute says so.  'mode' selects how indexed earnings are formed:
  'statute' : earnings * AWI(E-2)/AWI(y) exactly (415(b)(3)(A) -- no rounding)
  'cfr'     : exact quotient, product rounded to the nearer cent (20 CFR 404.211(d)(3);
              POMS RS 00601.020B 'yearly indexed earnings')
  'poms'    : quotient rounded to 7 decimals (POMS RS 00605.925 charts), product truncated after the
              third decimal and then rounded half-up to the cent (POMS RS 00605.925 A)
"""
from fractions import Fraction as F
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

def load_awi():
    d = json.load(open(os.path.join(ROOT, 'data', 'awi.json')))
    return {int(k): F(v) for k, v in d.items() if re.fullmatch(r'\d+\.\d\d', v)}

AWI = load_awi()

# OASDI contribution and benefit base (taxable maximum), 1951-2027.  1951-1994 from 42 U.S.C. 430/415(e)
# history as reproduced in the POMS indexing charts; 1995+ recomputed and checked in derived_check.py.
def load_base():
    ch = json.load(open(os.path.join(ROOT, 'data', 'poms_factors.json')))
    b = {}
    for e, rows in ch.items():
        for (y, mx, avg, fac) in rows:
            b[y] = mx
    # extend with statutory formula (checked against FR notices) for years not in the charts
    NOCOLA = {2010, 2011, 2016}
    for Y in range(1995, 2028):
        if Y not in b:
            prev = b[Y - 1]
            q = F(60600) * AWI[Y - 2] / AWI[1992] / 300
            b[Y] = prev if Y in NOCOLA else max(prev, int(q + F(1, 2)) * 300)
    return b

BASE = load_base()

# COLA percentages in tenths of a percent, keyed by the year whose December (or June, pre-1983) they take effect
COLA_PUBLISHED = {1975: 80, 1976: 64, 1977: 59, 1978: 65, 1979: 99, 1980: 143, 1981: 112, 1982: 74, 1983: 35,
    1984: 35, 1985: 31, 1986: 13, 1987: 42, 1988: 40, 1989: 47, 1990: 54, 1991: 37, 1992: 30, 1993: 26, 1994: 28,
    1995: 26, 1996: 29, 1997: 21, 1998: 13, 1999: 25,  # 1999 shown as corrected (2.4 + 0.1 restored 7/2001)
    2000: 35, 2001: 26, 2002: 14, 2003: 21, 2004: 27, 2005: 41, 2006: 33, 2007: 23, 2008: 58, 2009: 0, 2010: 0,
    2011: 36, 2012: 17, 2013: 15, 2014: 17, 2015: 0, 2016: 3, 2017: 20, 2018: 28, 2019: 16, 2020: 13, 2021: 59,
    2022: 87, 2023: 32, 2024: 25, 2025: 28, 2026: 36}
# Statutory recomputation with the exact arithmetical mean (415(i)(1)(G)); differs in 1977, 1985, 1990, 1998
# (1999 also differs from the 2.4 originally paid, but is shown corrected above).  See cola_hist.py/cola_check.py.
COLA_STATUTE = dict(COLA_PUBLISHED)
COLA_STATUTE.update({1977: 58, 1985: 32, 1990: 53, 1998: 14})

def floor_to(x, q):
    """largest multiple of q that is <= x (x >= 0)"""
    return F((x / q).__floor__()) * q

def ceil_to(x, q):
    return F(-((-x / q).__floor__())) * q

def round_half_up(x, q):
    return F((x / q + F(1, 2)).__floor__()) * q

DIME, DOLLAR, CENT = F(1, 10), F(1), F(1, 100)

def bend_points(E):
    r = AWI[E - 2] / AWI[1977]
    return int(round_half_up(180 * r, 1)), int(round_half_up(1085 * r, 1))

def family_bend_points(E):
    r = AWI[E - 2] / AWI[1977]
    return tuple(int(round_half_up(a * r, 1)) for a in (230, 332, 433))

def attain_age_date(by, bm, bd, age):
    """Common-law rule (20 CFR 404.2(c)(4)): an age is attained on the day before the birthday anniversary.
    Returns (year, month, day)."""
    import datetime
    try:
        anniv = datetime.date(by + age, bm, bd)
    except ValueError:  # Feb 29
        anniv = datetime.date(by + age, 3, 1)
    d = anniv - datetime.timedelta(days=1)
    return d.year, d.month, d.day

def eligibility_year(by, bm, bd):
    return attain_age_date(by, bm, bd, 62)[0]

def computation_years(by, bm, bd):
    E = eligibility_year(by, bm, bd)
    y21 = attain_age_date(by, bm, bd, 21)[0]
    start = max(1951, y21 + 1)
    elapsed = max(0, E - start)          # years after 1950 (or the age-21 year) and before E
    n = max(2, elapsed - 5)
    return E, start, elapsed, n

def index_earnings(earn, E, mode='statute'):
    """earn: dict year -> integer dollars (already capped).  Returns dict year -> indexed amount."""
    iy = E - 2
    out = {}
    for y, e in earn.items():
        e = F(min(e, BASE.get(y, e)))
        if y > iy:
            out[y] = e
            continue
        qt = AWI[iy] / AWI[y]
        if mode == 'statute':
            out[y] = e * qt
        elif mode == 'cfr':
            out[y] = round_half_up(e * qt, CENT)
        elif mode == 'poms':
            f7 = round_half_up(qt, F(1, 10**7))
            x3 = floor_to(e * f7, F(1, 1000))
            out[y] = round_half_up(x3, CENT)
        else:
            raise ValueError(mode)
    return out

def aime(earn, by, bm, bd, mode='statute', through=None):
    E, start, elapsed, n = computation_years(by, bm, bd)
    last = E - 1 if through is None else through
    idx = index_earnings({y: v for y, v in earn.items() if start <= y <= last}, E, mode)
    top = sorted(idx.values(), reverse=True)[:n]
    total = sum(top, F(0))
    return int(floor_to(total / (12 * n), DOLLAR)), total, n, E

def pia_from_aime(a, E):
    b1, b2 = bend_points(E)
    raw = F(90, 100) * min(a, b1) + F(32, 100) * max(0, min(a, b2) - b1) + F(15, 100) * max(0, a - b2)
    if E <= 1982:  # 20 CFR 404.212(c) as written (see report for the 1981-82 statutory-date issue)
        return ceil_to(raw, DIME)
    return floor_to(raw, DIME)

def apply_colas(pia, E, through_year, table=COLA_PUBLISHED):
    """COLAs effective in or after the eligibility year E, through December of through_year."""
    p = pia
    for y in range(E, through_year + 1):
        c = table.get(y, 0)
        if c == 0:
            continue
        x = p * (1 + F(c, 1000))
        p = ceil_to(x, DIME) if y <= 1981 else floor_to(x, DIME)
    return p

def family_max(pia_at_elig, E):
    f1, f2, f3 = family_bend_points(E)
    p = pia_at_elig
    raw = (F(150, 100) * min(p, f1) + F(272, 100) * max(0, min(p, f2) - f1)
           + F(134, 100) * max(0, min(p, f3) - f2) + F(175, 100) * max(0, p - f3))
    return floor_to(raw, DIME)

def fra_months(by, bm, bd):
    """Retirement age (416(l)) in months, keyed on the year of attaining age 62."""
    E = eligibility_year(by, bm, bd)
    if E <= 1999: return 65 * 12
    if E <= 2004: return 65 * 12 + 2 * (E - 1999)
    if E <= 2016: return 66 * 12
    if E <= 2021: return 66 * 12 + 2 * (E - 2016)
    return 67 * 12

def reduced_benefit(pia, months_early):
    red = F(5, 9) / 100 * min(months_early, 36) + F(5, 12) / 100 * max(0, months_early - 36)
    mar = ceil_to(pia * red, DIME)                        # 402(q)(8)
    return floor_to(pia - mar, DOLLAR)                    # 415(g)

def drc_benefit(pia, months_late, by):
    # 402(w)(6): applicable percentage for those attaining 62 after 2004: 2/3 of 1% per month
    pct = F(2, 3) / 100
    return floor_to(pia * (1 + pct * months_late), DOLLAR)
