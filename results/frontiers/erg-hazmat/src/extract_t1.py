"""Extract ERG2024 Table 1 (initial isolation and protective action distances).

The pages are rotated 90 degrees in content: x grows down the rows, y decreases
left-to-right across the columns.  Row boundaries and column boundaries are taken
from the ruling segments drawn by the PDF (not guessed from text).

Usage: python -I extract_t1.py ERG.pdf OUTDIR first_pdfpage last_pdfpage offset
Writes table1.tsv (one line per ID/name entry, with its band's 12 values as printed)
and table1_raw.tsv (one line per band, raw cell strings).
"""
import sys, re, collections, csv
import fitz

PDF, OUT = sys.argv[1], sys.argv[2]
P0, P1, OFF = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
COLS = ['id', 'guide', 'name',
        's_iso_m', 's_iso_ft', 's_day_km', 's_day_mi', 's_night_km', 's_night_mi',
        'l_iso_m', 'l_iso_ft', 'l_day_km', 'l_day_mi', 'l_night_km', 'l_night_mi']
COLS_METRIC = ['id', 'guide', 'name', 's_iso_m', 's_day_km', 's_night_km', 'l_iso_m', 'l_day_km', 'l_night_km']
ALL = COLS

doc = fitz.open(PDF)
bands_out, entries = [], []

def segments(page):
    segs = []
    for dr in page.get_drawings():
        for it in dr['items']:
            if it[0] == 'l':
                a, b = it[1], it[2]
                if abs(a.x - b.x) < 0.1 and 10 < abs(a.y - b.y) < 130:
                    segs.append((round(a.x, 1), round(min(a.y, b.y), 1), round(max(a.y, b.y), 1)))
    return segs

for pno in range(P0, P1 + 1):
    page = doc[pno - 1]
    segs = segments(page)
    ycount = collections.Counter((y0, y1) for _, y0, y1 in segs)
    colints = sorted([k for k, c in ycount.items() if c >= 3], key=lambda k: -k[1])
    if len(colints) == 15:
        COLS = ALL
    elif len(colints) == 9:
        COLS = COLS_METRIC
    else:
        print(f'skip p{pno}: {len(colints)} column intervals', file=sys.stderr)
        continue
    # row boundaries = x positions of segments of the ID column
    idint = colints[0]
    xb = sorted({x for x, y0, y1 in segs if (y0, y1) == idint})
    words = page.get_text('words')
    for bi in range(len(xb) - 1):
        xa, xz = xb[bi], xb[bi + 1]
        ylo, yhi = colints[-1][0] - 1, colints[0][1] + 1
        bw = [w for w in words if xa < (w[0] + w[2]) / 2 < xz and ylo <= (w[1] + w[3]) / 2 <= yhi]
        if not bw:
            continue
        cells = [[] for _ in COLS]
        for w in bw:
            yc = (w[1] + w[3]) / 2
            for ci, (y0, y1) in enumerate(colints):
                if y0 - 0.5 <= yc <= y1 + 0.5:
                    cells[ci].append(w)
                    break
            else:
                raise SystemExit(f'p{pno}: word outside columns {w}')
        def lines(ws):
            ws = sorted(ws, key=lambda w: (round(w[0], 0), -w[1]))
            out = []
            for w in ws:
                if out and abs(out[-1][0] - w[0]) < 2.5:
                    out[-1][1].append(w)
                else:
                    out.append([w[0], [w]])
            return [(x, ' '.join(t[4] for t in sorted(l, key=lambda t: -t[1]))) for x, l in out]
        L = [lines(c) for c in cells]
        raw = {COLS[i]: ' / '.join(t for _, t in L[i]) for i in range(len(COLS))}
        raw.update(pdfpage=pno, page=pno - OFF, band=bi)
        # 'Refer to Table 3' spans large-spill columns
        allval = ' '.join(raw[c] for c in COLS[3:])
        raw['refer_t3'] = int('Refer' in allval)
        bands_out.append(raw)
        ids = L[0]
        guides = L[1]
        if len(ids) != len(guides):
            raise SystemExit(f'p{pno} band {bi}: ids {ids} guides {guides}')
        names = [[] for _ in ids]
        for x, t in L[2]:
            k = max([i for i, (xi, _) in enumerate(ids) if xi <= x + 1.5] or [0])
            names[k].append(t)
        for i, ((x, idt), (_, gt)) in enumerate(zip(ids, guides)):
            e = dict(pdfpage=pno, page=pno - OFF, band=bi, id=idt, guide=gt, name=' '.join(names[i]),
                     n_in_band=len(ids), refer_t3=raw['refer_t3'])
            for c in COLS[3:]:
                e[c] = raw[c]
            entries.append(e)

with open(f'{OUT}/table1.tsv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['pdfpage', 'page', 'band', 'n_in_band', 'id', 'guide', 'name', 'refer_t3'] + ALL[3:], delimiter='\t')
    w.writeheader(); [w.writerow(e) for e in entries]
with open(f'{OUT}/table1_raw.tsv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['pdfpage', 'page', 'band', 'refer_t3'] + ALL, delimiter='\t')
    w.writeheader(); [w.writerow(b) for b in bands_out]
print(len(bands_out), 'bands;', len(entries), 'entries')
