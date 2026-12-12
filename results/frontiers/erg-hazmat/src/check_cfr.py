"""ERG2024 vs 49 CFR 172.101: coverage, TIH, class/guide, polymerization (P).

Usage: python -I check_cfr.py WORK_EN HMT.tsv OUT.json
"""
import sys, re, json, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import load_tsv, norm_name

W, HMT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
Y = load_tsv(f'{W}/yellow.tsv')
T1 = load_tsv(f'{W}/table1.tsv')
H = [r for r in load_tsv(HMT) if r['kind'] == 'entry' and r['id']]

def sps(r):
    return [x.strip() for x in r['sp'].split(',') if x.strip()]

TIH_SP = {'1', '2', '3', '4', '6'}
res = {}
erg_ids = {r['id'] for r in Y if r['id'] != '----'}
erg_green_ids = {r['id'] for r in Y if r['green'] == '1'}
t1_ids = {r['id'] for r in T1}
cfr_by_id = collections.defaultdict(list)
for r in H:
    cfr_by_id[r['id'][2:]].append(r)
cfr_ids = set(cfr_by_id)

# (a) coverage
res['cfr_ids_not_in_erg'] = sorted(
    [dict(id=i, entries=[dict(prefix=r['id'][:2], desc=r['desc'], cls=r['cls'], sp=r['sp'], sym=r['sym']) for r in cfr_by_id[i]])
     for i in cfr_ids - erg_ids], key=lambda d: d['id'])
res['erg_ids_not_in_cfr'] = sorted(erg_ids - cfr_ids)

# (c) TIH
tih = collections.defaultdict(list)
for r in H:
    s = set(sps(r))
    if s & TIH_SP:
        tih[r['id'][2:]].append(dict(desc=r['desc'], cls=r['cls'], sp=sorted(s & (TIH_SP | {'5', '13'})), prefix=r['id'][:2]))
res['cfr_tih_ids'] = len(tih)
res['cfr_tih_entries'] = sum(len(v) for v in tih.values())
res['cfr_tih_not_green'] = sorted([dict(id=i, cfr=v, erg=[dict(guide=r['guide'], green=r['green'], name=r['name'], page=r['page']) for r in Y if r['id'] == i])
                                  for i, v in tih.items() if i not in erg_green_ids], key=lambda d: d['id'])
res['cfr_tih_not_in_table1'] = sorted(i for i in tih if i not in t1_ids)
# ERG green IDs where no CFR entry carries a TIH special provision
res['erg_green_not_cfr_tih'] = sorted([dict(id=i, cfr=[dict(desc=r['desc'], cls=r['cls'], sp=r['sp'], prefix=r['id'][:2]) for r in cfr_by_id.get(i, [])],
                                            erg=[r['name'] for r in Y if r['id'] == i and r['green'] == '1'])
                                       for i in erg_green_ids if i not in tih], key=lambda d: d['id'])
# SP13 (inhalation-hazard marking, not PIH): are they green?
sp13 = collections.defaultdict(list)
for r in H:
    if '13' in sps(r):
        sp13[r['id'][2:]].append(r['desc'])
res['cfr_sp13'] = [dict(id=i, desc=v, erg_green=i in erg_green_ids, in_t1=i in t1_ids) for i, v in sorted(sp13.items())]

json.dump(res, open(OUT, 'w'), indent=1)
print('CFR IDs', len(cfr_ids), 'ERG IDs', len(erg_ids))
print('CFR not in ERG', len(res['cfr_ids_not_in_erg']), [d['id'] for d in res['cfr_ids_not_in_erg']])
print('ERG not in CFR', len(res['erg_ids_not_in_cfr']))
print('CFR TIH ids', res['cfr_tih_ids'], 'entries', res['cfr_tih_entries'])
print('TIH not green', len(res['cfr_tih_not_green']), [d['id'] for d in res['cfr_tih_not_green']])
print('TIH not in T1', res['cfr_tih_not_in_table1'])
print('green not CFR-TIH', len(res['erg_green_not_cfr_tih']), [d['id'] for d in res['erg_green_not_cfr_tih']])
print('SP13', [(d['id'], d['erg_green']) for d in res['cfr_sp13']])
