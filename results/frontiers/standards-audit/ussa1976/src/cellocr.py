"""Third OCR read on suspicious cells: crop the cell from the 300-dpi page,
upscale x3, run tesseract --psm 7 with a digit whitelist, re-evaluate.

Usage: python3 -I cellocr.py cellsA.csv cellsB.csv pages_dir out.csv
Writes all suspicious cells with the three reads and a status:
  resolved_ocr   - third read is within tolerance (earlier reads were OCR errors)
  needs_visual   - third read still outside tolerance (or unreadable)
"""
import csv
import os
import subprocess
import sys

sys.path.insert(0, './lean-frontiers/standards-audit/ussa1976/src')
from parse_ocr import parse_num, parse_exp, TABLES  # noqa: E402

TRUNC = {'P_mb', 'P_torr', 'P_ratio', 'mu_ratio', 'eta_ratio', 'kt_ratio'}
SPEC = {t: {n: (k, i, d) for n, k, i, d in spec} for t, spec in TABLES.items()}
FIXDEC = {'T': 3, 't': 3, 'TM': 3, 'g': 4, 'Hp': 1, 'V': 2, 'M': 3, 'Cs': 2, 'alt2': 0}


def err_of(printed, r):
    col = r['col']
    try:
        v = float(printed)
    except ValueError:
        return None
    m = float(r['model'])
    if col in ('t', 'alt2'):
        v, m = abs(v), abs(m)
    nd = FIXDEC.get(col)
    if nd is None:
        nd = len(printed.split('.')[1]) if '.' in printed else 4
    return (v - m) * 10 ** nd


def ok(col, e):
    if e is None:
        return False
    if col in TRUNC:
        return -1.02 <= e <= 0.02
    return abs(e) <= 0.52


def load(p):
    d = {}
    for r in csv.DictReader(open(p)):
        d.setdefault((r['page'], r['alt'], r['col']), r)
    return d


def main(a, b, pages, outp):
    A, B = load(a), load(b)
    cand = []
    for k in sorted(set(A) | set(B)):
        ra, rb = A.get(k), B.get(k)
        bad = False
        for r in (ra, rb):
            if r is not None and not ok(r['col'], err_of(r['printed'], r)):
                bad = True
        if bad:
            cand.append((k, ra, rb))
    print('suspicious cells', len(cand), file=sys.stderr)
    out = []
    tmp = '/tmp/sa/cell'
    os.makedirs(tmp, exist_ok=True)
    for (pg, alt, col), ra, rb in cand:
        r = ra or rb
        box = (ra or {}).get('box') or (rb or {}).get('box')
        if not box:
            continue
        x0, y0, x1, y1 = map(int, box.split(','))
        x0 -= 12; y0 -= 6; x1 += 12; y1 += 6
        png = os.path.join(tmp, 'c.png')
        subprocess.run(['magick', os.path.join(pages, 'p-%03d.png' % int(pg)), '-crop',
                        '%dx%d+%d+%d' % (x1 - x0, y1 - y0, x0, y0), '+repage', '-resize', '300%',
                        '-bordercolor', 'white', '-border', '30', png], check=True)
        res = subprocess.run(['tesseract', 'c.png', '-', '--psm', '7', '-c',
                              'tessedit_char_whitelist=0123456789.-+'],
                             capture_output=True, cwd=tmp)
        raw3 = res.stdout.decode('utf-8', 'replace').strip()
        kind, idig, dec = SPEC[r['table']][col]
        v3 = parse_num(raw3, kind, idig, dec, signed=col in ('t', 'alt2'))
        e3 = err_of(v3, r) if v3 else None
        status = 'resolved_ocr' if ok(col, e3) else 'needs_visual'
        out.append(dict(page=pg, alt=alt, col=col, table=r['table'], kind=r['kind'],
                        model=r['model'], readA=(ra or {}).get('printed', ''),
                        readB=(rb or {}).get('printed', ''), read3=v3 or '', raw3=raw3,
                        errA=err_of(ra['printed'], ra) if ra else '',
                        errB=err_of(rb['printed'], rb) if rb else '',
                        err3='' if e3 is None else e3, box=box, status=status))
    with open(outp, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print(Counter(o['status'] for o in out))


if __name__ == '__main__':
    main(*sys.argv[1:5])
