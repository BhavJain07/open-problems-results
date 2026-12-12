"""Load the CelesTrak GP/TLE snapshot used in this study.

All objects are kept as (name, line1, line2); duplicates by catalog number are
dropped (first occurrence wins).  Only near-Earth objects (SGP4 period < 225
min, i.e. method 'n') are used in the study, because the interval SGP4 port and
the Lean envelope theorem cover the near-Earth branch only.
"""
import os
from fractions import Fraction
from sgp4.api import Satrec, WGS72

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
GROUPS = ['active', 'fengyun-1c-debris', 'cosmos-2251-debris',
          'iridium-33-debris', 'cosmos-1408-debris']

# Window used throughout: 2026 day 346.0 (2026-12-12 00:00 UTC) + 7 days.
WINDOW_YEAR = 2026
WINDOW_DAY0 = Fraction(346)
WINDOW_DAYS = 7


def load(groups=GROUPS):
    seen = set()
    out = []
    for g in groups:
        with open(os.path.join(DATA, g + '.tle')) as f:
            lines = [l.rstrip('\n') for l in f if l.strip()]
        for k in range(0, len(lines) - 2, 3):
            name, l1, l2 = lines[k].strip(), lines[k + 1], lines[k + 2]
            if not (l1.startswith('1 ') and l2.startswith('2 ')):
                continue
            cat = l1[2:7]
            if cat in seen:
                continue
            seen.add(cat)
            out.append((name, l1, l2, g))
    return out


def epoch_exact(l1):
    """TLE epoch as (year, exact Fraction day-of-year)."""
    yy = int(l1[18:20])
    year = 2000 + yy if yy < 57 else 1900 + yy
    day = Fraction(l1[20:32].strip())
    return year, day


def days_from_window_start(l1):
    """Exact (Fraction) days from window start to the TLE epoch (epoch - T0)."""
    year, day = epoch_exact(l1)
    # only years 2025/2026 occur in the snapshot
    assert year in (2025, 2026), year
    if year == 2025:
        day = day - 365
    return day - WINDOW_DAY0


def near_earth(sat):
    import math
    return 2 * math.pi / sat.no_kozai < 225.0


def satrecs(objs):
    sats = []
    for name, l1, l2, g in objs:
        s = Satrec.twoline2rv(l1, l2, WGS72)
        sats.append(s)
    return sats
