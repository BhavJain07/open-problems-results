"""ERG2024 vs Canadian TDG Regulations Schedule 1 (SOR/2001-286, Justice Canada XML).

TDG special provision 23 = shipping document must say "toxic by inhalation"
(the TDG marker for TIH).  Checks coverage of UN numbers and TIH highlighting.
Usage: python -I check_tdg.py TDG.xml WORK_EN OUT.json
"""
import sys, re, html, json, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import load_tsv

xml, W, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(xml, encoding='utf-8-sig').read()
# SP 23 text, for the record
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s)))
rows = []
for m in re.finditer(r'<row\b[^>]*>(.*?)</row>', s, flags=re.S):
    ents = re.findall(r'<entry\b[^>]*?(?:/>|>(.*?)</entry>)', m.group(1), flags=re.S)
    cells = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', e or ''))).strip() for e in ents]
    if cells and re.fullmatch(r'(UN|NA)\d{4}', cells[0]) and len(cells) >= 5:
        rows.append(dict(id=cells[0], name=cells[1], cls=cells[2], pg=cells[3], sp=cells[4]))
Y = load_tsv(f'{W}/yellow.tsv')
erg = {r['id'] for r in Y}
green = {r['id'] for r in Y if r['green'] == '1'}
t1 = {r['id'] for r in load_tsv(f'{W}/table1.tsv')}
ids = {r['id'][2:] for r in rows}
def sps(r):
    return [x.strip() for x in r['sp'].split(',')]
tih = collections.defaultdict(list)
for r in rows:
    if '23' in sps(r):
        tih[r['id'][2:]].append(r['name'] + ' [' + r['cls'] + ']')
cls23 = {r['id'][2:] for r in rows if r['cls'].startswith('2.3')}
res = dict(
    n_rows=len(rows), n_ids=len(ids),
    tdg_not_in_erg=sorted(i for i in ids - erg if not i.startswith('0')),
    tdg_explosives_not_in_erg=len([i for i in ids - erg if i.startswith('0')]),
    erg_not_in_tdg=sorted(i for i in erg - ids if i != '----'),
    tdg_sp23_ids=len(tih),
    tdg_sp23_not_green=sorted([dict(id=i, tdg=v, erg=[(r['guide'], r['green'], r['name']) for r in Y if r['id'] == i]) for i, v in tih.items() if i not in green], key=lambda d: d['id']),
    tdg_cls23_not_green=sorted(i for i in cls23 if i not in green),
    tdg_sp23_not_in_t1=sorted(i for i in tih if i not in t1),
)
json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
for k, v in res.items():
    print(k, v if not isinstance(v, list) or len(v) < 60 else (len(v), v[:60]))
