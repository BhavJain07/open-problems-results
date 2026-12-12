"""Cross-dataset check (5): CTF 'Structured summary: tracking progress' (Table 4) in the BTR vs
the CRT national totals of the same Party.

For every Party with a CTF-NDC workbook in the mirror, the script downloads the workbook (it is
small), extracts the rows whose label begins "Total emissions and removals" / "Where applicable,
total GHG emissions and removals consistent with coverage of the NDC" / "Annual anthropogenic
emissions", together with the year columns, and compares them with the CRT totals (with and
without LULUCF) from the Table 10 trend sheet of the Party's BTR CRT submission, when it is cached.
"""
import json
import os
import re
import sys
import urllib.request
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cache  # noqa
import xlsx  # noqa
from check import Sheet, Cell  # noqa
from check_cross import year_cols  # noqa
from manifest import BASE, R2, resolve  # noqa

OUT = os.path.join(cache.ROOT, 'dl', 'ctf')


def find_ctf():
    res = {}
    for party in sorted(os.listdir(BASE)):
        for sub in ('BTR2', 'BTR1'):
            d = os.path.join(BASE, party, sub)
            if not os.path.isdir(d):
                continue
            cands = []
            for dp, dn, fn in os.walk(d):
                for f in fn:
                    if re.search(r'CTF[-_ ]?NDC|CTF_Tables_NDC|NDC_Progress', f, re.I) and f.lower().endswith(('.xlsx', '.xlsm')):
                        t = resolve(os.path.join(dp, f))
                        if t:
                            cands.append((f, os.path.basename(t)))
            if cands:
                res[party] = (sub, sorted(cands)[-1])
                break
    return res


def extract(path):
    wb = xlsx.Workbook(path)
    out = []
    for nm in wb.sheets:
        if not nm.replace(' ', '').lower().startswith('table4'):
            continue
        sh = Sheet(nm, wb.read(nm))
        # year header: row with >=1 4-digit years in columns >= 5
        years = {}
        for r in sh.rows[:15]:
            for c in range(3, 30):
                x = sh.get(r, c)
                if x and x.text and re.fullmatch(r'(19|20)\d\d', str(x.text).strip()):
                    years[c] = int(str(x.text).strip())
            if years:
                break
        for r in sh.rows:
            lab = sh.label(r).strip()
            low = lab.lower()
            if low.startswith('total emissions and removals') or low.startswith('where applicable, total') or \
                    low.startswith('annual anthropogenic emissions') or low.startswith('total net ghg') or \
                    low.startswith('total ghg'):
                unit = sh.get(r, 3)
                for c, y in years.items():
                    x = sh.get(r, c)
                    if x and x.num:
                        out.append(dict(sheet=nm, row=r, col=xlsx.num2col(c), label=lab[:120],
                                        unit=unit.text if unit else '', year=y, value=x.text))
    return out


def crt_totals(party):
    """national totals with/without LULUCF per year from cached BTR-CRT (or latest) Table10s6"""
    best = {}
    for sub in ('BTR1', 'BTR2', 'CRT2024', 'CRT2026', 'CRT2025'):
        d = os.path.join(cache.ROOT, 'cache', party, sub)
        if not os.path.isdir(d):
            continue
        ys = [int(f[:4]) for f in os.listdir(d) if f.endswith('.json.gz')]
        meta, raw = cache.load(party, sub, max(ys))
        if 'Table10s6' not in raw:
            continue
        t = Sheet('Table10s6', raw['Table10s6'])
        yc = year_cols(t)
        rows = {}
        for r in t.rows:
            low = t.label(r).lower()
            if low.startswith('total (without lulucf') and 'indirect' not in low and 'wo' not in rows:
                rows['wo'] = r
            elif low.startswith('total (with lulucf') and 'indirect' not in low and 'wi' not in rows:
                rows['wi'] = r
        tot = {}
        for y, c in yc.items():
            for k, r in rows.items():
                x = t.get(r, c)
                if x and x.num:
                    tot.setdefault(y, {})[k] = x.text
        best[sub] = tot
    return best


def main():
    os.makedirs(OUT, exist_ok=True)
    found = find_ctf()
    results = []
    for party, (sub, (fname, key)) in found.items():
        path = os.path.join(OUT, key)
        if not os.path.exists(path):
            try:
                req = urllib.request.Request(R2 + key, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=60) as r, open(path, 'wb') as f:
                    f.write(r.read())
            except Exception as e:
                results.append(dict(party=party, error=repr(e)))
                continue
        try:
            rows = extract(path)
        except Exception as e:
            results.append(dict(party=party, file=fname, error=repr(e)))
            continue
        tots = crt_totals(party)
        for x in rows:
            v = F(x['value'])
            cmp = {}
            for s, tt in tots.items():
                if x['year'] in tt:
                    for k, val in tt[x['year']].items():
                        cmp['%s:%s' % (s, k)] = float(v - F(val))
            x.update(party=party, btr=sub, file=fname, key=key, diffs=cmp)
            results.append(x)
    with open(os.path.join(cache.ROOT, 'work', 'ctf_compare.json'), 'w') as f:
        json.dump(results, f, indent=0)
    print(len(found), 'parties with CTF-NDC;', len(results), 'rows')


if __name__ == '__main__':
    main()
