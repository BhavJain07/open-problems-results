"""Cross-tabulate the Table 3 template patterns (P1, P3) by the CRT tool version in the file name.
Writes work/template_by_tool.json."""
import json
import os
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cache  # noqa
from check import Sheet, header_map  # noqa

pat = json.load(open(os.path.join(cache.ROOT, 'work', 'table3_patterns.json')))
P1 = set((a[0], a[2]) for a in pat['P1'])
P3 = set((a[0], a[2]) for a in pat['P3'])
out = {'P1': defaultdict(Counter), 'P3': defaultdict(Counter)}
for p, s, y in cache.files():
    meta, raw = cache.load(p, s, y)
    if meta.get('role') in ('previous', 'btr') or 'Table3' not in raw:
        continue
    m = re.search(r'CRT[-_](\d{4})', meta.get('file', ''))
    v = '2026' if s == 'CRT2026' else (m.group(1) if m else '?')
    t = Sheet('Table3', raw['Table3'])
    inv = {}
    for c, g in header_map(t).items():
        inv.setdefault(g, c)
    c = t.code_rows()
    for name, row, gas, w, hits in (('P1', '3.A.1', 'CH4', 28, P1), ('P3', '3.D.1', 'N2O', 265, P3)):
        if not all(g in inv for g in (gas, 'TOTAL')) or row not in c:
            out[name][v]['n/a'] += 1
            continue
        if (p, y) in hits:
            out[name][v]['pattern'] += 1
            continue
        J, X = t.get(c[row], inv['TOTAL']), t.get(c[row], inv[gas])
        if J is not None and J.num and X is not None and X.num:
            ok = abs(J.v - w * X.v) <= J.r + w * X.r + F(1, 10 ** 9) * abs(J.v)
            out[name][v]['correct' if ok else 'other'] += 1
        else:
            out[name][v]['notation key'] += 1
json.dump(out, open(os.path.join(cache.ROOT, 'work', 'template_by_tool.json'), 'w'), indent=1)
for k, d in out.items():
    for v, cnt in sorted(d.items()):
        print(k, v, dict(cnt))
