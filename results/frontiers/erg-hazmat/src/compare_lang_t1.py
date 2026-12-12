"""Cross-language comparison of ERG2024 Table 1 and Table 3 values (EN/FR/ES).

Table 1: per ID number, the set of metric value tuples
  (small iso m, small day km, small night km, large iso m, large day km, large night km)
must be the same in all editions (names differ by language; water/land variants
give two tuples).  ES also prints imperial values; those are compared with EN.
Table 3: per (UN number, row index) the 7 metric values (and ES imperial).
Usage: python -I compare_lang_t1.py WORK OUT.json
"""
import sys, re, json, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import load_tsv

W, OUT = sys.argv[1], sys.argv[2]
MET = ['s_iso_m', 's_day_km', 's_night_km', 'l_iso_m', 'l_day_km', 'l_night_km']
IMP = ['s_iso_ft', 's_day_mi', 's_night_mi', 'l_iso_ft', 'l_day_mi', 'l_night_mi']

def nv(s):
    s = s.replace(',', '.').strip().strip('()')
    s = re.sub(r'\s*(km|mi|m|ft|pies)$', '', s).strip()
    if re.match(r'^(Refer|Consult|to Table|la Tabla|le Tableau)', s) or 'Tabl' in s:
        return 'T3'
    s = {'11+': '11.0+', '7+': '7.0+'}.get(s, s)
    return s

def t1(L, cols):
    d = collections.defaultdict(set)
    rows = collections.defaultdict(list)
    for r in load_tsv(f'{W}/{L}/table1.tsv'):
        tup = tuple(nv(r[c]) for c in cols)
        d[r['id']].add(tup)
        rows[r['id']].append(dict(page=r['page'], name=r['name'], vals=tup))
    return d, rows

res = {}
en, enr = t1('en', MET)
en_i, _ = t1('en', IMP)
for L in ('fr', 'es'):
    o, orr = t1(L, MET)
    out = dict(only_en=sorted(set(en) - set(o)), only_other=sorted(set(o) - set(en)), metric_diff=[])
    for i in sorted(set(en) & set(o)):
        if en[i] != o[i]:
            out['metric_diff'].append(dict(id=i, en=enr[i], other=orr[i]))
    if L == 'es':
        oi, oir = t1('es', IMP)
        out['imperial_diff'] = [dict(id=i, en=sorted(en_i[i]), es=sorted(oi[i])) for i in sorted(set(en_i) & set(oi)) if en_i[i] != oi[i]]
    res['t1_' + L] = out
    print('T1', L, {k: len(v) for k, v in out.items()})
    for x in out['metric_diff']:
        print('   ', x['id'], 'EN', [(r['page'], r['vals']) for r in x['en']], '|', L, [(r['page'], r['vals']) for r in x['other']])

# Table 3 (ES/FR via layout text, simple numeric rows)
def t3_rows(path, metric_only):
    rows = []
    for line in open(path, encoding='utf-8'):
        toks = line.split()
        nums = [t for t in toks if re.fullmatch(r'\(?\d+(?:[.,]\d+)?\+?\)?', t)]
        need = 7 if metric_only else 14
        if len(nums) == need and re.fullmatch(r'\(?\d+(?:[.,]\d+)?\+?\)?', toks[-1]):
            rows.append([nv(x) for x in nums])
    return rows
t3 = {'en': t3_rows(f'{W}/en/t3_layout.txt', False), 'es': t3_rows(f'{W}/es/t3_layout.txt', False),
      'fr': t3_rows(f'{W}/fr/t3_layout.txt', True)}
en_m = [r[0:1] + r[2::2] for r in t3['en']]
en_i = [r[1::2] for r in t3['en']]
es_m = [r[0:1] + r[2::2] for r in t3['es']]
es_i = [r[1::2] for r in t3['es']]
res['t3_rows'] = {k: len(v) for k, v in t3.items()}
res['t3_fr_metric_diff_cells'] = [(i, j, en_m[i][j], t3['fr'][i][j]) for i in range(len(en_m)) for j in range(7) if en_m[i][j] != t3['fr'][i][j]]
res['t3_es_metric_diff_cells'] = [(i, j, en_m[i][j], es_m[i][j]) for i in range(len(en_m)) for j in range(7) if en_m[i][j] != es_m[i][j]]
res['t3_es_imperial_diff_cells'] = [(i, j, en_i[i][j], es_i[i][j]) for i in range(len(en_i)) for j in range(7) if en_i[i][j] != es_i[i][j]]
e20 = t3_rows(f'{W}/en2020/t3_layout.txt', False)
e20_m = [r[0:1] + r[2::2] for r in e20]
res['t3_es_equals_en2020_metric'] = (es_m == e20_m)
res['t3_es_equals_en2020_full'] = (t3['es'] == [[nv(x) for x in r] for r in e20])
print('T3 rows', res['t3_rows'])
print('T3 FR metric cells differing from EN2024:', len(res['t3_fr_metric_diff_cells']))
print('T3 ES metric cells differing from EN2024:', len(res['t3_es_metric_diff_cells']), 'of', 7 * len(en_m))
print('T3 ES imperial cells differing from EN2024:', len(res['t3_es_imperial_diff_cells']))
print('T3 ES == EN2020 (metric):', res['t3_es_equals_en2020_metric'], ' (all 14 cols):', res['t3_es_equals_en2020_full'])
json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
