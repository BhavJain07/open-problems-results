"""Cross-language check of ERG2024 yellow pages (EN vs FR vs ES).

Compares, per ID number, the set of guide numbers and whether any entry is
highlighted; and the multiset of (guide, green) pairs. Names are language-
specific and are not compared.
Usage: python -I compare_lang.py WORK OUT.json
"""
import sys, json, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import load_tsv

W, OUT = sys.argv[1], sys.argv[2]
langs = {}
for L in ('en', 'fr', 'es'):
    Y = load_tsv(f'{W}/{L}/yellow.tsv')
    d = collections.defaultdict(lambda: dict(guides=set(), green=set(), pairs=set(), rows=[]))
    for r in Y:
        e = d[r['id']]
        e['guides'].add(r['guide']); e['green'].add(r['green']); e['pairs'].add((r['guide'], r['green']))
        e['rows'].append((r['page'], r['guide'], r['green'], r['name']))
    langs[L] = d
res = {}
for L in ('fr', 'es'):
    a, b = langs['en'], langs[L]
    out = dict(only_en=sorted(set(a) - set(b)), only_other=sorted(set(b) - set(a)), guide_diff=[], green_diff=[], pair_diff=[])
    for i in sorted(set(a) & set(b)):
        if a[i]['guides'] != b[i]['guides']:
            out['guide_diff'].append(dict(id=i, en=a[i]['rows'], other=b[i]['rows']))
        elif a[i]['green'] != b[i]['green']:
            out['green_diff'].append(dict(id=i, en=a[i]['rows'], other=b[i]['rows']))
        elif a[i]['pairs'] != b[i]['pairs']:
            out['pair_diff'].append(dict(id=i, en=a[i]['rows'], other=b[i]['rows']))
    res[L] = out
    print(L, {k: len(v) for k, v in out.items()})
    for k in ('only_en', 'only_other'):
        print('  ', k, out[k])
    for k in ('guide_diff', 'green_diff', 'pair_diff'):
        for x in out[k]:
            print('  ', k, x['id'], 'EN', [(r[1], r[2], r[3][:40]) for r in x['en']], '|', L.upper(), [(r[1], r[2], r[3][:40]) for r in x['other']])
json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
