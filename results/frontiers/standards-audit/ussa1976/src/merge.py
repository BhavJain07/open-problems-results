"""Merge the two OCR passes cell by cell; keep only cells where both passes
read the same printed string. Writes merged cells CSV and a summary.

Usage: python3 -I merge.py cellsA.csv cellsB.csv merged.csv
"""
import csv
import sys
from collections import Counter, defaultdict

TRUNC = {'P_mb', 'P_torr', 'P_ratio', 'mu_ratio', 'eta_ratio', 'kt_ratio'}


def key(r):
    return (r['page'], r['alt'], r['col'])


def load(p):
    d = {}
    for r in csv.DictReader(open(p)):
        k = key(r)
        if k in d:          # duplicate altitude on a page (altitude misread) -> drop both
            d[k] = None
        else:
            d[k] = r
    return d


def main(a, b, outp):
    A, B = load(a), load(b)
    keys = sorted(set(A) | set(B), key=lambda k: (int(k[0]), int(k[1]), k[2]))
    out = []
    stat = defaultdict(Counter)
    for k in keys:
        ra, rb = A.get(k), B.get(k)
        col = k[2]
        if ra is None or rb is None:
            stat[col]['single'] += 1
            r = ra or rb
            if r is None:
                continue
            out.append(dict(r, agree='single', printedB=''))
            continue
        same = ra['printed'] == rb['printed']
        # exponent agreement (only where both passes read an exponent)
        if ra.get('exp_printed') and rb.get('exp_printed') and ra['exp_printed'] != rb['exp_printed']:
            same = False
        stat[col]['agree' if same else 'disagree'] += 1
        out.append(dict(ra, agree='yes' if same else 'no', printedB=rb['printed']))
    with open(outp, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print('col agree disagree single | agreed: within-tol / outside')
    for col in sorted(stat):
        ok = bad = 0
        for r in out:
            if r['col'] != col or r['agree'] != 'yes':
                continue
            e = float(r['err_ulp'])
            if col in TRUNC:
                good = -1.02 <= e <= 0.02
            else:
                good = abs(e) <= 0.52
            if good is None:
                continue
            ok += good
            bad += (not good)
        print(col, stat[col]['agree'], stat[col]['disagree'], stat[col]['single'], '|', ok, bad)


if __name__ == '__main__':
    main(*sys.argv[1:4])
