"""Load cached CRT sheets."""
import gzip
import json
import os

ROOT = './lean-frontiers/ghg-inventories'


def load(party, sub, year):
    p = os.path.join(ROOT, 'cache', party, sub, '%d.json.gz' % year)
    with gzip.open(p, 'rt') as f:
        d = json.load(f)
    sheets = {}
    for nm, cells in d['sheets'].items():
        sheets[nm] = {(r, c): (k, t) for r, c, k, t in cells}
    return d['meta'], sheets


def files(party=None):
    base = os.path.join(ROOT, 'cache')
    for p in sorted(os.listdir(base)):
        if party and p != party:
            continue
        for s in sorted(os.listdir(os.path.join(base, p))):
            for f in sorted(os.listdir(os.path.join(base, p, s))):
                if f.endswith('.json.gz'):
                    yield p, s, int(f[:4])


def dump(sheet, maxw=22, rows=None):
    import xlsx
    rs = sorted(set(r for r, c in sheet))
    for r in rs:
        if rows and r not in rows:
            continue
        print(r, ' | '.join(xlsx.num2col(c) + ':' + sheet[(r, c)][1][:maxw].replace('\n', ' ')
                             for c in sorted(cc for rr, cc in sheet if rr == r)))
