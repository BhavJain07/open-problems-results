"""Classify findings and aggregate.

Classes (first matching rule wins):
  numerical     |d| <= 1e-9 * (|T| + sum|c x|)  or |d| in CO2e < 1e-6 kt (1 kg): summation-order noise
  confidential  a 'C' (confidential) notation key is involved: aggregate includes data shown as C
  notation-key  one side is a notation key (NO/NE/NA/IE) while the other side is a nonzero number
  unit-factor   the ratio reported/computed is 1000, 1/1000 (t vs kt, kg vs t) or a GWP factor
                (a CO2e cell holding a mass, or vice versa)
  gwp-set       the ratio equals an AR4/AR5 or SAR/AR5 GWP ratio for the gas involved
  rounding      |d| <= sum of half-units of the printed decimals of the cells involved
  substantive   none of the above
"""
import json
import re
import math
import os
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F

ROOT = './lean-frontiers/ghg-inventories'
GW = {'CH4': (28, 25, 21), 'N2O': (265, 298, 310), 'SF6': (23500, 22800, 23900), 'NF3': (16100, 17200, None)}
ANNEX1 = {'Australia', 'Austria', 'Belarus', 'Belgium', 'Bulgaria', 'Canada', 'Croatia', 'Cyprus', 'Czechia',
          'Denmark', 'Estonia', 'European_Union_(EU)', 'Finland', 'France', 'Germany', 'Greece', 'Hungary',
          'Iceland', 'Ireland', 'Italy', 'Japan', 'Kazakhstan', 'Latvia', 'Liechtenstein', 'Lithuania',
          'Luxembourg', 'Malta', 'Monaco', 'Netherlands', 'New_Zealand', 'Norway', 'Poland', 'Portugal',
          'Romania', 'Russian_Federation', 'Slovakia', 'Slovenia', 'Spain', 'Sweden', 'Switzerland', 'Türkiye',
          'Ukraine', 'United_Kingdom_of_Great_Britain_and_Northern_Ireland', 'United_States_of_America'}


def is_key(t):
    if t is None:
        return False
    t = str(t).strip()
    if not t or any(ch.isdigit() for ch in t):
        return False
    return all(p.strip() in ('NO', 'NE', 'NA', 'IE', 'C', 'FX', 'NE1') for p in t.replace(';', ',').split(','))


def has_C(t):
    return is_key(t) and 'C' in [p.strip() for p in str(t).split(',')]


LOCALE = re.compile(r'^[+-]?(?:\d+|\d{1,3}(?:\.\d{3})+),\d+$')


def norm_num_text(t):
    """'1,69' -> '1.69'; '2.542,25' -> '2542.25' (decimal comma, dot thousands)."""
    if LOCALE.match(t):
        return t.replace('.', '').replace(',', '.')
    return t


def tofrac(t):
    if t is None or is_key(t):
        return F(0)
    t = norm_num_text(str(t).strip())
    try:
        return F(t)
    except Exception:
        return None


def half_unit(t):
    if t is None or is_key(t):
        return F(0)
    s = norm_num_text(str(t).strip()).lower()
    try:
        if 'e' in s:
            m, e = s.split('e')
            k = (len(m.split('.')[1]) if '.' in m else 0) - int(e)
        else:
            k = len(s.split('.')[1]) if '.' in s else 0
    except Exception:
        return F(0)
    return F(1, 2) / F(10) ** k if k >= 0 else F(1, 2) * F(10) ** (-k)


def near(a, b, rel=1e-6):
    return b != 0 and abs(a / b - 1) < rel


def factors(gas):
    out = [(F(10) ** k, 'power10') for k in range(-12, 13) if k != 0]
    for g, ws in GW.items():
        for w in ws:
            if w:
                out += [(F(w), 'gwp'), (F(1, w), 'gwp')]
    return out


def single_cell_factor(T, vals, budget, gas):
    """Does the identity hold (within the printed-rounding budget, scaled) after multiplying one
    single cell (the total or one term) by a factor f in {10^k} or a GWP / its inverse?"""
    S = sum((c * v for c, v, _ in vals), F(0))
    for f, kind in factors(gas):
        # total cell scaled
        if T != 0 and abs(T / f - S) <= budget * (1 + abs(1 / f)) + abs(S) * F(1, 10 ** 9):
            return dict(cell='total', factor=str(f), kind=kind)
        for i, (c, v, t) in enumerate(vals):
            if v == 0:
                continue
            S2 = S - c * v + c * v * f
            if abs(T - S2) <= budget * (1 + abs(f)) + abs(T) * F(1, 10 ** 9):
                return dict(cell='term%d' % i, value=t, factor=str(f), kind=kind)
    return None


def classify(x):
    chk = x['check']
    if chk in ('ra-sa>2%', 'ief-outside-ipcc', 'ief-below-methane', 'ief-impossible', 'negative'):
        return 'physical'
    if chk == 'ra-sa-pct':
        return 'substantive'
    if chk == 'table8:latest' and is_key(x['reported']) and str(x['reported']).strip() == 'NA':
        return 'structural'  # first CRT submission: Table 8 left NA
    if chk == 'table8:previous':
        return 'resubmission'  # 'previous submission' column vs our CRT2025 file
    if chk == 'ief-identity':
        rep = tofrac(x['reported'])
        comp = x.get('computed_float')
        if rep is not None and comp:
            r = float(rep) / comp
            for f in (1000, 0.001, 1e6, 1e-6):
                if near(r, f, 1e-4):
                    return 'unit-factor'
        if abs(x.get('diff_co2e') or 0) < 1e-6:
            return 'numerical'
        # IEFs are derived (printed with limited digits by some Parties): rounding of the IEF
        if rep is not None and comp and abs(float(rep) - comp) <= float(half_unit(x['reported'])) * 1.0001:
            return 'rounding'
        return 'substantive'
    terms = x.get('terms') or []
    T = tofrac(x['reported'])
    vals = [(tofrac(t[0]), tofrac(t[1]), t[1]) for t in terms]
    if T is None or any(v is None for _, v, _ in vals):
        return 'format'
    S = sum((c * v for c, v, _ in vals), F(0))
    d = T - S
    scale = abs(T) + sum(abs(c * v) for c, v, _ in vals)
    if scale and abs(d) <= scale * F(1, 10 ** 9):
        return 'numerical'
    if abs(x.get('diff_co2e') or 0) < 1e-6:
        return 'numerical'
    if has_C(x['reported']) or any(has_C(t[1]) for t in terms):
        return 'confidential'
    tk = is_key(x['reported'])
    allk = all(is_key(t[1]) for t in terms)
    if (tk and S != 0) or (allk and T != 0):
        return 'notation-key'
    budget = half_unit(x['reported']) + sum(abs(c) * half_unit(t) for c, _, t in vals)
    diag = single_cell_factor(T, vals, budget, x.get('gas'))
    if diag:
        x['diagnosis'] = diag
        return 'decimal-shift' if diag['kind'] == 'power10' else 'unit-factor'
    if T != 0 and S != 0:
        r = T / S
        for f in (1000, F(1, 1000)):
            if near(r, f, 1e-6):
                return 'unit-factor'
        g = x.get('gas')
        if g in GW:
            w5, w4, w2 = GW[g]
            for f in (w5, F(1, w5)):
                if near(r, f, 1e-6):
                    return 'unit-factor'
            for w in (w4, w2):
                if w and (near(r, F(w, w5), 1e-6) or near(r, F(w5, w), 1e-6)):
                    return 'gwp-set'
    budget = half_unit(x['reported']) + sum(abs(c) * half_unit(t) for c, _, t in vals)
    if abs(d) <= budget:
        return 'rounding'
    return 'substantive'


def load(fn):
    p = os.path.join(ROOT, 'work', fn)
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def main():
    L = load('findings_all.jsonl') + load('cross_findings_all.jsonl')
    pat = json.load(open(os.path.join(ROOT, 'work', 'table3_patterns.json')))
    P1 = set((a[0], a[1], a[2]) for a in pat['P1'])
    P2 = set((a[0], a[1], a[2]) for a in pat['P2'])
    P3 = set((a[0], a[1], a[2]) for a in pat.get('P3', []))
    for x in L:
        x['cls'] = classify(x)
        x['annex1'] = x['party'] in ANNEX1
    # template-level patterns in Table 3 (verified exactly by patterns.py)
    lulucf_n2o = {}
    for x in L:
        k = (x['party'], x['sub'], x['year'])
        lab = x.get('label', '')
        if x['cls'] in ('substantive', 'rounding') and x.get('sheet') == 'Table3' and x['check'] in ('gwp-row:Table3', 'sum:Table3'):
            if k in P1 and (lab.startswith('3.A.1 total') or (lab.startswith('3.A = sum') and '[TOTAL]' in lab)
                            or (lab.startswith('3.A.1 = sum') and '[TOTAL]' in lab)):
                x['cls'] = 'template'
                x['pattern'] = 'P1: 3.A.1 total CO2e includes 265 x N2O(3.B.1)'
            elif k in P3 and (lab.startswith('3.D.1 total') or (lab.startswith('3.D = sum') and '[TOTAL]' in lab)
                              or (lab.startswith('3.D.1 = sum') and '[TOTAL]' in lab)):
                x['cls'] = 'template'
                x['pattern'] = 'P3: 3.D.1 total CO2e = 265 x N2O(3.D.1.a + 3.D.1.b)'
            elif k in P2 and lab.startswith('3.B = sum') and '[TOTAL]' in lab:
                x['cls'] = 'template'
                x['pattern'] = 'P2: 3.B.5 indirect N2O row has no CO2e total'
            elif k in P2 and lab.startswith('3 = sum') and '[TOTAL]' in lab:
                x['cls'] = 'template'
                x['pattern'] = 'P2: 3.B.5 indirect N2O row has no CO2e total'
        if lab.startswith('4 = sum(') and x.get('gas') == 'N2O' and x['cls'] == 'substantive':
            lulucf_n2o[(k, x['sheet'])] = x.get('diff_float')
    for x in L:
        k = (x['party'], x['sub'], x['year'])
        lab = x.get('label', '')
        if lab.startswith('4 = sum(') and x['cls'] == 'substantive' and (k, x['sheet']) in lulucf_n2o:
            dn = lulucf_n2o[(k, x['sheet'])]
            if x.get('gas') == 'N2O' or (x.get('gas') == 'TOTAL' and abs(x['diff_float'] - 265 * dn) <= 1e-6 * max(1, abs(x['diff_float']))):
                x['cls'] = 'structural'
                x['pattern'] = 'sector-4 total includes N2O not shown in rows 4.A-4.H'
    with open(os.path.join(ROOT, 'work', 'findings_classified.jsonl'), 'w') as f:
        for x in L:
            f.write(json.dumps(x) + '\n')
    summ = json.load(open(os.path.join(ROOT, 'work', 'filesummary_all.json')))
    nchk = sum(s['nchecks'] for s in summ)
    print('files', len(summ), 'parties', len(set(s['party'] for s in summ)), 'checks(internal)', nchk)
    c = Counter((x['cls']) for x in L)
    print('classes', c)
    cc = Counter((x['check'].split(':')[0], x['cls']) for x in L)
    for k, n in sorted(cc.items()):
        print('  ', k, n)
    # national-total level substantive per party-year
    nat = defaultdict(float)
    for x in L:
        if x['cls'] not in ('substantive', 'unit-factor', 'gwp-set', 'notation-key'):
            continue
        lab = x.get('label', '')
        if lab.startswith('T ') or lab.startswith('Total with') or lab.startswith('Total without') or \
                lab.startswith('T = sum'):
            k = (x['party'], x['sub'], x['year'])
            nat[k] = max(nat[k], abs(x.get('diff_co2e') or 0))
    print('national-level party-years with inconsistency:', len(nat), 'parties', len(set(k[0] for k in nat)))
    json.dump([[k[0], k[1], k[2], v] for k, v in sorted(nat.items())],
              open(os.path.join(ROOT, 'work', 'national_level.json'), 'w'))


if __name__ == '__main__':
    main()
