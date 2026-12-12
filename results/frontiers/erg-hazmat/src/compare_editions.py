"""Compare ERG2020 and ERG2024 Tables 1 and 3 cell by cell.

For each (entry, field) present in both editions, classify the metric/imperial pair:
  both unchanged / both changed / metric changed only / imperial changed only.
A "metric changed only" cell whose 2024 pair is inconsistent is a stale imperial value.
"""
import sys, re, json, collections
from fractions import Fraction as F
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import load_tsv, norm_name

A, B, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
C = F('1.609344')

def t1(path):
    d = {}
    for r in load_tsv(f'{path}/table1.tsv'):
        d[(r['id'], norm_name(r['name']).lower())] = r
    return d

def strip(s):
    return s.strip().strip('()').replace(' km', '').replace(' mi', '').replace(' m', '').replace(' ft', '')

def norm_cap(s):
    s = strip(s)
    return {'11+': '11.0+', '7+': '7.0+'}.get(s, s)

def pair_ok(k, m, tol):
    if k.endswith('+') or m.endswith('+'):
        return k == '11.0+' and m == '7.0+'
    k, m = F(k), F(m)
    return max(k - tol, (m - tol) * C) <= min(k + tol, (m + tol) * C)

res = collections.defaultdict(list)
a, b = t1(A), t1(B)
res['t1_only_2020'] = sorted(set(a) - set(b))
res['t1_only_2024'] = sorted(set(b) - set(a))
stats = collections.Counter()
for k in sorted(set(a) & set(b)):
    ra, rb = a[k], b[k]
    for sz in ('s', 'l'):
        pairs = [(f'{sz}_iso_m', f'{sz}_iso_ft')] + [(f'{sz}_{t}_km', f'{sz}_{t}_mi') for t in ('day', 'night')]
        for mf, if_ in pairs:
            ma, ia, mb, ib = norm_cap(ra[mf]), norm_cap(ra[if_]), norm_cap(rb[mf]), norm_cap(rb[if_])
            if ma in ('', 'Refer') or mb in ('', 'Refer'):
                continue
            cls = ('same' if ma == mb else 'mchg') + '/' + ('same' if ia == ib else 'ichg')
            stats[cls] += 1
            if cls in ('mchg/same', 'same/ichg'):
                rec = dict(table=1, id=k[0], name=rb['name'], page24=rb['page'], field=mf.rsplit('_', 1)[0],
                           m2020=ma, i2020=ia, m2024=mb, i2024=ib)
                if mf.endswith('_km'):
                    rec['consistent2024_nearest'] = pair_ok(mb, ib, F('0.05'))
                    rec['consistent2024_lenient'] = pair_ok(mb, ib, F('0.1'))
                res[cls].append(rec)

def t3(path):
    d = {}
    for r in load_tsv(f'{path}/table3.tsv'):
        un = re.findall(r'UN\d{4}', r['material'])[0]
        d[(un, r['container'])] = r
    return d
a3, b3 = t3(A), t3(B)
res['t3_keys_only_2020'] = sorted(set(a3) - set(b3))
res['t3_keys_only_2024'] = sorted(set(b3) - set(a3))
for k in sorted(set(a3) & set(b3)):
    ra, rb = a3[k], b3[k]
    for p in ('iso', 'dl', 'dm', 'dh', 'nl', 'nm', 'nh'):
        mf, if_ = (('iso_m', 'iso_ft') if p == 'iso' else (f'{p}_km', f'{p}_mi'))
        ma, ia, mb, ib = norm_cap(ra[mf]), norm_cap(ra[if_]), norm_cap(rb[mf]), norm_cap(rb[if_])
        cls = ('same' if ma == mb else 'mchg') + '/' + ('same' if ia == ib else 'ichg')
        stats['t3 ' + cls] += 1
        if cls in ('mchg/same', 'same/ichg'):
            rec = dict(table=3, id=k[0], container=k[1], field=p, m2020=ma, i2020=ia, m2024=mb, i2024=ib)
            if p != 'iso':
                rec['consistent2024_nearest'] = pair_ok(mb, ib, F('0.05'))
                rec['consistent2024_lenient'] = pair_ok(mb, ib, F('0.1'))
            res['t3 ' + cls].append(rec)
res['stats'] = dict(stats)
json.dump(res, open(OUT, 'w'), indent=1, default=str)
print(dict(stats))
for k in ('mchg/same', 'same/ichg', 't3 mchg/same', 't3 same/ichg'):
    print('==', k, len(res[k]))
    for r in res[k]:
        print('  ', r)
print('only2020', len(res['t1_only_2020']), 'only2024', len(res['t1_only_2024']))
