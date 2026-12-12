"""Cross-table and cross-year exact checks.

(a) trend:  Table10 (in the latest-year file of a submission) vs the annual Summary tables of the
    same submission, for every year column and category row (CO2e total, CO2, CH4, N2O).
(b) table8: Table8s1 'Latest submission' columns vs Summary2 of the same file; 'Difference'
    columns vs Latest-Previous; 'Previous submission' columns vs the previous submission
    (CRT2025 Table10) where available.
(c) recalc: CRT2025 vs CRT2026 national totals per year (descriptive).
Same tolerance rule as check.py.
"""
import json
import os
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cache  # noqa
from check import Sheet, Finder, ref, header_map, GWP, code_of  # noqa


def year_cols(sh):
    out = {}
    for c in range(3, 80):
        x = sh.get(8, c)
        if x and x.text and str(x.text).strip().isdigit():
            y = int(str(x.text).strip())
            if 1980 <= y <= 2030:
                out[y] = c
        elif x and x.num and 1980 <= x.v <= 2030 and x.v.denominator == 1:
            out[int(x.v)] = c
    return out


T10 = {'Table10s1': ('TOTAL', 'Summary2', 1), 'Table10s2': ('CO2', 'Summary1', 1),
       'Table10s3': ('CH4', 'Summary1', 1), 'Table10s4': ('N2O', 'Summary1', 1)}


def main():
    parties = set(sys.argv[1:])
    byps = defaultdict(list)
    for p, s, y in cache.files():
        if parties and p not in parties:
            continue
        byps[(p, s)].append(y)
    allf, stats = [], Counter()
    recalc = []
    for (p, s), years in sorted(byps.items()):
        ymax = max(years)
        meta, raw = cache.load(p, s, ymax)
        if meta.get('role') in ('previous', 'btr'):
            continue
        sh = {n: Sheet(n, c) for n, c in raw.items()}
        fd = Finder(p, s, ymax, meta)
        annual = {}
        for y in years:
            m, r = cache.load(p, s, y)
            annual[y] = {n: Sheet(n, c) for n, c in r.items() if n in ('Summary1', 'Summary2', 'Table8s1')}
        # previous submission (CRT2025) Table10
        prev = None
        if s == 'CRT2026':
            pd = os.path.join(cache.ROOT, 'cache', p, 'CRT2025')
            if os.path.isdir(pd):
                py = max(int(f[:4]) for f in os.listdir(pd) if f.endswith('.json.gz'))
                pm, pr = cache.load(p, 'CRT2025', py)
                prev = {n: Sheet(n, c) for n, c in pr.items()}
        # (a) trend tables
        for tn, (gas, sn, mult) in T10.items():
            t = sh.get(tn)
            if not t:
                continue
            yc = year_cols(t)
            codes = t.code_rows()
            codes.pop('__memo__', None)
            for y, col in yc.items():
                if y not in annual or sn not in annual[y]:
                    continue
                a = annual[y][sn]
                ha = header_map(a)
                gc = [c for c, g in ha.items() if g == gas]
                if not gc:
                    continue
                ac = a.code_rows()
                for cd, r in codes.items():
                    if cd not in ac:
                        continue
                    x, z = t.get(r, col), a.get(ac[cd], gc[0])
                    if x is None or z is None or not (x.num or z.num):
                        continue
                    if x.is_key and z.is_key:
                        continue
                    w = GWP['AR5'].get(gas, 1) if sn == 'Summary1' else 1
                    fd.identity('trend:' + tn, tn, x, ref(tn, r, col), [(1, z, '%d:%s' % (y, ref(sn, ac[cd], gc[0])))],
                                label='%s %s year %d: Table10 = annual %s' % (cd, gas, y, sn), gas=gas, gwp=w)
        # (b) Table8s1
        for y in years:
            t8 = annual[y].get('Table8s1')
            s2 = annual[y].get('Summary2')
            if not t8 or not s2:
                continue
            h2 = header_map(s2)
            inv2 = {}
            for c, g in h2.items():
                inv2.setdefault(g, c)
            c2 = s2.code_rows()
            c8 = t8.code_rows()
            c8.pop('__memo__', None)
            # gas blocks: header row 7 has gas names at block starts
            blocks = {}
            for c in range(3, 40):
                x = t8.get(7, c)
                if x and isinstance(x.text, str) and x.text.strip() in ('CO2', 'CH4', 'N2O'):
                    blocks[x.text.strip()] = c
            for gas, c0 in blocks.items():
                cprev, clat, cdiff, cpct = c0, c0 + 1, c0 + 2, c0 + 3
                for cd, r in c8.items():
                    lat = t8.get(r, clat)
                    if cd in c2 and gas in inv2 and lat is not None:
                        z = s2.get(c2[cd], inv2[gas])
                        if z is not None and (lat.num or z.num) and not (lat.is_key and z.is_key):
                            fd.identity('table8:latest', 'Table8s1', lat, '%d:%s' % (y, ref('Table8s1', r, clat)),
                                        [(1, z, '%d:%s' % (y, ref('Summary2', c2[cd], inv2[gas])))],
                                        label='%s %s year %d: Table8 latest = Summary2' % (cd, gas, y), gas=gas)
                    pv, df = t8.get(r, cprev), t8.get(r, cdiff)
                    if lat is not None and pv is not None and df is not None and df.num and (lat.num or pv.num):
                        fd.identity('table8:diff', 'Table8s1', df, '%d:%s' % (y, ref('Table8s1', r, cdiff)),
                                    [(1, lat, 'latest'), (-1, pv, 'previous')],
                                    label='%s %s year %d: difference = latest - previous' % (cd, gas, y), gas=gas)
                    # previous vs CRT2025 Table10
                    if prev is not None and pv is not None and (pv.num):
                        tn = {'CO2': 'Table10s2', 'CH4': 'Table10s3', 'N2O': 'Table10s4'}[gas]
                        t10 = prev.get(tn)
                        if t10:
                            yc = year_cols(t10)
                            cc = t10.code_rows()
                            if y in yc and cd in cc:
                                z = t10.get(cc[cd], yc[y])
                                if z is not None and z.num:
                                    stats['table8prev_checks'] += 1
                                    fd.identity('table8:previous', 'Table8s1', pv, '%d:%s' % (y, ref('Table8s1', r, cprev)),
                                                [(GWP['AR5'][gas], z, 'CRT2025:%s' % ref(tn, cc[cd], yc[y]))],
                                                label='%s %s year %d: Table8 previous = CRT2025 Table10' % (cd, gas, y),
                                                gas=gas, note='previous-submission values may refer to a later resubmission')
        # (c) recalculation magnitude, national total with LULUCF (Table10s1 'T' row) and w/o
        if prev is not None and 'Table10s1' in sh and 'Table10s1' in prev:
            a, b = sh['Table10s1'], prev['Table10s1']
            ya, yb = year_cols(a), year_cols(b)
            ca, cb = a.code_rows(), b.code_rows()
            for cd in ['T', '1', '2', '3', '4', '5']:
                if cd not in ca or cd not in cb:
                    continue
                for y in sorted(set(ya) & set(yb)):
                    x, z = a.get(ca[cd], ya[y]), b.get(cb[cd], yb[y])
                    if x is not None and z is not None and x.num and z.num:
                        recalc.append(dict(party=p, code=cd, year=y, crt2026=float(x.v), crt2025=float(z.v),
                                           diff=float(x.v - z.v)))
        allf.extend(fd.out)
        stats['checks'] += fd.nchecks
        print(p, s, 'checks', fd.nchecks, 'findings', len(fd.out), flush=True)
    tag = '_'.join(sorted(parties)) if parties else 'all'
    with open(os.path.join(cache.ROOT, 'work', 'cross_findings_%s.jsonl' % tag), 'w') as f:
        for x in allf:
            f.write(json.dumps(x) + '\n')
    with open(os.path.join(cache.ROOT, 'work', 'recalc_%s.json' % tag), 'w') as f:
        json.dump(recalc, f)
    print(stats, Counter(x['check'] for x in allf))


if __name__ == '__main__':
    main()
