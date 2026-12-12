"""Exact tests of three template-level patterns in Table 3 (agriculture), per file:
P1: Total-GHG cell of row 3.A.1 (cattle, enteric) = 28*CH4(3.A.1) + 265*N2O(3.B.1)  [manure N2O of
    cattle added into the enteric row]
P3: Total-GHG cell of row 3.D.1 (direct N2O, managed soils) = 265*(N2O(3.D.1.a) + N2O(3.D.1.b)),
    i.e. subcategories 3.D.1.c-g are left out of the row's CO2e total
P2: Total-GHG cell of row 3.B.5 (indirect N2O) left empty/notation key while N2O(3.B.5) > 0, so that
    3.B total CO2e exceeds the sum of displayed rows by 265*N2O(3.B.5)
Writes work/table3_patterns.json"""
import json
import os
import sys
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cache  # noqa
from check import Sheet, header_map  # noqa

out = {'P1': [], 'P1_fail': [], 'P2': [], 'P3': [], 'n_files': 0}
for p, s, y in cache.files():
    meta, raw = cache.load(p, s, y)
    if meta.get('role') in ('previous', 'btr') or 'Table3' not in raw:
        continue
    out['n_files'] += 1
    t = Sheet('Table3', raw['Table3'])
    hm = header_map(t)
    inv = {}
    for c, g in hm.items():
        inv.setdefault(g, c)
    if not all(g in inv for g in ('CH4', 'N2O', 'TOTAL')):
        continue
    c = t.code_rows()
    if '3.A.1' in c and '3.B.1' in c:
        J, D, E = t.get(c['3.A.1'], inv['TOTAL']), t.get(c['3.A.1'], inv['CH4']), t.get(c['3.B.1'], inv['N2O'])
        if J is not None and J.num and D is not None and D.num:
            base = 28 * D.v
            tol = J.r + 28 * D.r + F(1, 10 ** 9) * abs(J.v)
            if abs(J.v - base) > tol:
                if E is not None and E.num and abs(J.v - base - 265 * E.v) <= tol + 265 * E.r:
                    out['P1'].append([p, s, y, J.text, D.text, E.text])
                else:
                    out['P1_fail'].append([p, s, y, J.text, D.text, E.text if E else None])
    if '3.D.1' in c and '3.D.1.a' in c and '3.D.1.b' in c:
        J, E = t.get(c['3.D.1'], inv['TOTAL']), t.get(c['3.D.1'], inv['N2O'])
        a, b = t.get(c['3.D.1.a'], inv['N2O']), t.get(c['3.D.1.b'], inv['N2O'])
        if J is not None and J.num and E is not None and E.num:
            tol = J.r + 265 * E.r + F(1, 10 ** 9) * abs(J.v)
            if abs(J.v - 265 * E.v) > tol and a is not None and b is not None and a.num and b.num \
                    and abs(J.v - 265 * (a.v + b.v)) <= tol + 265 * (a.r + b.r):
                out['P3'].append([p, s, y, J.text, E.text, a.text, b.text])
    if '3.B.5' in c and '3.B' in c:
        J5, E5 = t.get(c['3.B.5'], inv['TOTAL']), t.get(c['3.B.5'], inv['N2O'])
        if E5 is not None and E5.num and E5.v != 0 and (J5 is None or not J5.num):
            out['P2'].append([p, s, y, E5.text])
json.dump(out, open(os.path.join(cache.ROOT, 'work', 'table3_patterns.json'), 'w'))
print('files', out['n_files'], 'P1', len(out['P1']), 'parties', len(set(x[0] for x in out['P1'])),
      'P1 other', len(out['P1_fail']), 'P3', len(out['P3']), 'parties', len(set(x[0] for x in out['P3'])), 'P2', len(out['P2']), 'parties', len(set(x[0] for x in out['P2'])))
print('P1_fail', out['P1_fail'][:8])
