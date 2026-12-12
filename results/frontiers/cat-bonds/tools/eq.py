"""Earthquake-trigger audits: magnitude rounding readings, depth/box revision cliffs, grid-line incidence,
risk-period time-zone readings.  All decisions made with exact decimals (fractions) parsed from the
agency's text, never from binary floats, except where the float reading is itself the variant studied.

Inputs (data/raw): comcat_m65_1990_2026.csv, comcat_mx_m5.csv, us2000ahv0_history.tsv, us60003sc0_history.tsv
"""
import csv, json, math, os, sys
from fractions import Fraction as F
from datetime import datetime, timezone, timedelta
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'raw')


# ------------------------------------------------------------------ rounding readings
def r_half_up(s):
    """Chile 2023 PT-13 digit rule == decimal half-up to one decimal."""
    return Decimal(s).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)


def r_half_even(s):
    """IEEE/banker's reading of 'rounded to the nearest tenth' on the exact decimal."""
    return Decimal(s).quantize(Decimal('0.1'), rounding=ROUND_HALF_EVEN)


def r_float(s):
    """What a spreadsheet-free script does: Python round(float(s), 1) on the binary double."""
    return Decimal(repr(round(float(s), 1)))


def r_digit_trunc(s):
    """Literal reading of the Chile digit rule that looks only at the 2nd decimal (ignores 3rd+)."""
    d = Decimal(s)
    hund = int((d * 100) % 10)
    base = (d * 10).to_integral_value(rounding='ROUND_FLOOR') / 10
    return base + (Decimal('0.1') if hund >= 5 else 0)


def rounding_stats(path):
    rows = list(csv.DictReader(open(path)))
    n = len(rows)
    two = [r for r in rows if len(r['mag'].split('.')[-1]) >= 2 and r['mag'].split('.')[-1][1:] .strip('0')]
    ties = [r for r in rows if Decimal(r['mag']) * 100 % 10 == 5 and Decimal(r['mag']) * 1000 % 10 == 0]
    disagree_he = [r for r in rows if r_half_up(r['mag']) != r_half_even(r['mag'])]
    disagree_fl = [r for r in rows if r_half_up(r['mag']) != r_float(r['mag'])]
    return dict(n=n, with_hundredths=len(two), exact_ties=len(ties),
                halfup_vs_halfeven_disagree=len(disagree_he), halfup_vs_float_disagree=len(disagree_fl),
                examples_ties=[(r['time'], r['mag'], r['magType'], r['place'], str(r_half_up(r['mag'])),
                                str(r_half_even(r['mag'])), str(r_float(r['mag']))) for r in ties[:12]],
                examples_float=[(r['time'], r['mag'], r['magType'], r['place'], str(r_half_up(r['mag'])),
                                 str(r_float(r['mag']))) for r in disagree_fl[:12]])


# ------------------------------------------------------------------ grid-line incidence
def on_half_degree(s):
    return (Decimal(s) * 2) % 1 == 0


def gridline_stats(path):
    rows = list(csv.DictReader(open(path)))
    hit = [r for r in rows if on_half_degree(r['latitude']) or on_half_degree(r['longitude'])]
    return dict(n=len(rows), on_half_degree_line=len(hit),
                examples=[(r['time'], r['latitude'], r['longitude'], r['mag'], r['place']) for r in hit[:10]])


# ------------------------------------------------------------------ revision histories
def box_id(lat, lon, size=F(1, 2)):
    """Half-open box index (south/west closed, north/east open) on an aligned grid of the given size."""
    return (math.floor(F(lat) / size), math.floor(F(lon) / size))


def history(path, depth_limits=(F(60), F(120))):
    out = []
    for line in open(path):
        t, kind, src, status, mag, mtype, lat, lon, dep, etime = line.rstrip('\n').split('\t')
        if kind != 'origin' or src != 'us':
            continue
        out.append(dict(update=t, mag=mag, magType=mtype, mag_halfup=str(r_half_up(mag)), lat=lat, lon=lon,
                        depth=dep, depth_le_120=F(dep) <= 120, depth_band='shallow(0,60]' if F(dep) <= 60 else
                        ('deep(60,120]' if F(dep) <= 120 else '>120'),
                        box_half_deg=box_id(lat, lon), origin_time=etime))
    return out


# ------------------------------------------------------------------ risk-period readings
def risk_period_readings():
    """Mexico 2024 Class A: Risk Period = [00:00:00 Eastern on day after Issue Date, 23:59:59 Pacific
    on April 17, 2028]; 'Date of Occurrence' = 'the date of such Earthquake as reported by the
    Earthquake Reporting Source' (USGS reports UTC).  Issue Date April 24, 2024 (Artemis/WB).
    Reading I (instant): the origin instant lies in the Risk Period.
    Reading D (date): the UTC calendar date reported by USGS lies between the local calendar dates
    of the start (Eastern) and the end (Pacific)."""
    start = datetime(2024, 4, 25, 4, 0, 0, tzinfo=timezone.utc)       # 00:00 EDT = 04:00 UTC
    end = datetime(2028, 4, 18, 6, 59, 59, tzinfo=timezone.utc)       # 23:59:59 PDT = 06:59:59 UTC
    d0, d1 = datetime(2024, 4, 25).date(), datetime(2028, 4, 17).date()
    w = []
    for name, t in [('start_window', datetime(2024, 4, 25, 2, 30, tzinfo=timezone.utc)),
                    ('end_window', datetime(2028, 4, 18, 3, 0, tzinfo=timezone.utc)),
                    ('last_second', datetime(2028, 4, 18, 6, 59, 59, 500000, tzinfo=timezone.utc))]:
        inst = start <= t <= end
        date = d0 <= t.date() <= d1
        w.append(dict(case=name, utc=t.isoformat(), reading_instant=inst, reading_utc_date=date,
                      unix_ms=int(t.timestamp() * 1000)))
    hours = (4 + 7)  # disagreement windows: 00:00-04:00 UTC on 2024-04-25 and 00:00-06:59:59 UTC on 2028-04-18
    return dict(start_utc=start.isoformat(), end_utc=end.isoformat(), witnesses=w,
                disagreement_hours_total=hours,
                disagreement_fraction=hours / ((end - start).total_seconds() / 3600))


def main():
    out = {}
    out['rounding_global_M6.5'] = rounding_stats(os.path.join(RAW, 'comcat_m65_1990_2026.csv'))
    out['rounding_mexico_M5'] = rounding_stats(os.path.join(RAW, 'comcat_mx_m5.csv'))
    out['gridline_mexico_M5'] = gridline_stats(os.path.join(RAW, 'comcat_mx_m5.csv'))
    out['gridline_global_M6.5'] = gridline_stats(os.path.join(RAW, 'comcat_m65_1990_2026.csv'))
    out['chiapas2017'] = history(os.path.join(RAW, 'us2000ahv0_history.tsv'))
    out['peru2019'] = history(os.path.join(RAW, 'us60003sc0_history.tsv'))
    out['risk_period'] = risk_period_readings()
    for k, v in out.items():
        print('==', k)
        if isinstance(v, list):
            for r in v:
                print('  ', r)
        else:
            for kk, vv in v.items():
                print('  ', kk, vv)
    os.makedirs('results', exist_ok=True)
    json.dump(out, open('results/eq.json', 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
