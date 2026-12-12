"""Extract ERG2024 yellow (ID order) and blue (name order) index pages.

Usage: python -I extract_yb.py ERG.pdf OUTDIR [lang]
Writes yellow.tsv and blue.tsv: pdfpage, printed page, column, id, guide, green, name.
'green' = 1 if the entry's first line lies inside a green-filled rectangle
(TIH/PIH highlight), detected from the vector drawing commands, not from text.
"""
import sys, re, csv
import fitz

PDF, OUT = sys.argv[1], sys.argv[2]
LANG = sys.argv[3] if len(sys.argv) > 3 else 'en'
# page ranges (1-based PDF pages) per edition
RANGES = {
    'en': dict(yellow=(31, 89), blue=(91, 149), offset=2, yh='ID', bh='Name', bg='Guide'),
    'fr': dict(yellow=(31, 87), blue=(89, 143), offset=2, yh='NIP', bh='Nom', bg='Guide'),
    'es': dict(yellow=(33, 93), blue=(95, 153), offset=2, yh='Nro.', bh='Nombre', bg='Guía'),
}
R = RANGES[LANG]

def is_green(fill):
    if not fill:
        return False
    r, g, b = fill[:3]
    return g > 0.6 and r < 0.75 and b < 0.45 and g - r > 0.15

def green_rects(page):
    out = []
    for dr in page.get_drawings():
        if is_green(dr.get('fill')):
            for it in dr['items']:
                if it[0] == 're':
                    out.append(fitz.Rect(it[1]))
                elif it[0] == 'qu':
                    out.append(it[1].rect)
            if not any(it[0] in ('re', 'qu') for it in dr['items']):
                out.append(dr['rect'])
    return out

def lines_in(words, x0, x1):
    ws = [w for w in words if x0 <= w[0] < x1]
    ws.sort(key=lambda w: (round(w[1]), w[0]))
    lines = []
    for w in ws:
        if lines and abs(lines[-1][0][1] - w[1]) < 2.5:
            lines[-1].append(w)
        else:
            lines.append([w])
    for l in lines:
        l.sort(key=lambda w: w[0])
    lines.sort(key=lambda l: l[0][1])
    return lines

IDPAT = re.compile(r'^(\d{4}|—+|–+)$')
GPAT = re.compile(r'^\d{3}P?$')

def in_green(line, rects):
    x = (line[0][0] + line[0][2]) / 2
    y = (line[0][1] + line[0][3]) / 2
    return any(r.x0 - 0.5 <= x <= r.x1 + 0.5 and r.y0 - 0.5 <= y <= r.y1 + 0.5 for r in rects)

def page_cols(words, hdr):
    xs = sorted(w[0] for w in words if w[4] == hdr and w[1] < 40)
    cols = []
    for x in xs:                      # merge duplicate header words (overlaid text)
        if not cols or x - cols[-1] > 50:
            cols.append(x)
    assert len(cols) == 2, xs
    return cols[0], cols[1]

doc = fitz.open(PDF)
rows_y, rows_b = [], []

# ---------- yellow ----------
for pno in range(R['yellow'][0], R['yellow'][1] + 1):
    page = doc[pno - 1]
    words = [w for w in page.get_text('words') if w[1] > 38 and w[1] < 525]
    hdrw = page.get_text('words')
    c0, c1 = page_cols(hdrw, R['yh'])
    rects = green_rects(page)
    for ci, (xa, xb) in enumerate([(c0 - 3, c1 - 3), (c1 - 3, 1e9)]):
        cur = None
        for line in lines_in(words, xa, xb):
            toks = [w[4] for w in line]
            # ID may be split into two em-dashes
            if len(toks) >= 2 and toks[0] in ('—', '–') and toks[1] in ('—', '–'):
                toks = ['——'] + toks[2:]
            if len(toks) >= 2 and IDPAT.match(toks[0]) and GPAT.match(toks[1]) and line[0][0] < xa + 12:
                cur = dict(pdfpage=pno, page=pno - R['offset'], col=ci,
                           id=toks[0] if toks[0][0].isdigit() else '----',
                           guide=toks[1], green=int(in_green(line, rects)),
                           name=' '.join(toks[2:]))
                rows_y.append(cur)
            else:
                if cur is None:
                    raise SystemExit(f'orphan yellow line p{pno}: {toks}')
                cur['name'] += ' ' + ' '.join(toks)

# ---------- blue ----------
for pno in range(R['blue'][0], R['blue'][1] + 1):
    page = doc[pno - 1]
    hdrw = page.get_text('words')
    words = [w for w in hdrw if w[1] > 38 and w[1] < 525]
    c0, c1 = page_cols(hdrw, R['bh'])
    gx0 = sorted(w[0] for w in hdrw if w[4] == R['bg'] and w[1] < 40)
    gx = [x for i, x in enumerate(gx0) if i == 0 or x - gx0[i - 1] > 50]
    rects = green_rects(page)
    for ci, (xa, xb) in enumerate([(c0 - 3, c1 - 3), (c1 - 3, 1e9)]):
        gcol = gx[ci] - 3
        cur = None
        for line in lines_in(words, xa, xb):
            toks = [w[4] for w in line]
            xs = [w[0] for w in line]
            # collapse a split em-dash ID
            if len(toks) >= 2 and toks[-1] in ('—', '–') and toks[-2] in ('—', '–'):
                toks = toks[:-2] + ['——']; xs = xs[:-2] + [xs[-2]]
            if len(toks) >= 2 and GPAT.match(toks[-2]) and IDPAT.match(toks[-1]) and xs[-2] >= gcol:
                cur = dict(pdfpage=pno, page=pno - R['offset'], col=ci,
                           id=toks[-1] if toks[-1][0].isdigit() else '----',
                           guide=toks[-2], green=int(in_green(line, rects)),
                           name=' '.join(toks[:-2]))
                rows_b.append(cur)
            else:
                if any(GPAT.match(t) and x >= gcol for t, x in zip(toks, xs)):
                    raise SystemExit(f'suspicious blue line p{pno}: {toks}')
                if cur is None:
                    raise SystemExit(f'orphan blue line p{pno}: {toks}')
                cur['name'] += ' ' + ' '.join(toks)

for fn, rows in (('yellow.tsv', rows_y), ('blue.tsv', rows_b)):
    with open(f'{OUT}/{fn}', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['pdfpage', 'page', 'col', 'id', 'guide', 'green', 'name'], delimiter='\t')
        w.writeheader()
        for r in rows:
            r['name'] = re.sub(r'\s+', ' ', r['name']).strip()
            w.writerow(r)
print(len(rows_y), 'yellow;', len(rows_b), 'blue;',
      sum(r['green'] for r in rows_y), 'green yellow;', sum(r['green'] for r in rows_b), 'green blue')
