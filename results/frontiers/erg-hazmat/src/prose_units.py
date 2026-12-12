"""Scan ERG prose (guides, front/back matter) for metric (imperial) pairs.

Reports, per language, the map metric-value -> {imperial values} with page lists,
and pairs whose ratio deviates from the exact conversion by more than 10 %.
Usage: python -I prose_units.py layout.txt LANG skip_from skip_to OUT.json
(skip_from..skip_to = PDF page range of the green tables, which are handled elsewhere)
"""
import sys, re, json, collections
from fractions import Fraction as F

path, lang, s0, s1, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
pages = open(path, encoding='utf-8').read().split('\f')
M = r'(?:meters|metres|mètres|metros|m)'
I = r'(?:feet|ft|pieds|pi|pies|miles?|milles?|millas?|mi)'
pat = re.compile(r'(?<![\d.,])(\d{1,3}(?:[ ,]\d{3})*|\d+)\s*' + M + r'\s*\(\s*(\d+(?:[.,/]\d+)?(?:\s\d/\d)?)\s*' + I + r'\s*\)')
FT, MI = F('0.3048'), F('1609.344')
pairs = collections.defaultdict(lambda: collections.defaultdict(list))
for pno, p in enumerate(pages, 1):
    if s0 <= pno <= s1:
        continue
    t = re.sub(r'\s+', ' ', p)
    for m in pat.finditer(t):
        metric = int(re.sub(r'[ ,]', '', m.group(1)))
        unit = re.search(I, t[m.start(2):m.end()]).group(0)
        pairs[metric][(m.group(2), unit)].append(pno)
res, bad = {}, []
for metric in sorted(pairs):
    res[metric] = {f'{v} {u}': pg for (v, u), pg in pairs[metric].items()}
    for (v, u), pg in pairs[metric].items():
        if u.startswith(('f', 'p')):            # feet / pieds / pies
            imp = F(v.replace(',', '.')) * FT
        else:
            if '/' in v:
                a, b = v.split('/'); imp = F(int(a), int(b)) * MI
            else:
                imp = F(v.replace(',', '.')) * MI
        dev = float(imp / metric - 1)
        if abs(dev) > 0.10:
            bad.append(dict(metric_m=metric, imperial=f'{v} {u}', exact=float(imp), dev=round(dev, 3), pages=pg))
json.dump(dict(pairs=res, off_by_more_than_10pct=bad), open(out, 'w'), indent=1, ensure_ascii=False)
print(lang)
for metric in sorted(res):
    print('  ', metric, {k: len(v) for k, v in res[metric].items()})
print('  >10% off:', bad)
