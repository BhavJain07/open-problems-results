"""Parse tesseract TSV output of USSA-1976 Tables I-III (metric) into rows.

Usage: python3 -I parse_ocr.py <ocr_dir> <out_csv>
Columns are found by clustering the right edges of OCR words (the tables are
printed in a fixed-pitch line-printer font, numbers right-aligned).
"""
import csv
import os
import re
import sys

TABLES = {
    # table: list of (field, kind, int_digits, decimals)
    'I': [('alt1', 'int', None, 0), ('alt2', 'int', None, 0), ('T', 'fix', 3, 3),
          ('t', 'var', None, 3), ('TM', 'fix', 3, 3),
          ('P_mb', 'man', 1, 4), ('P_mb_e', 'exp', 0, 0),
          ('P_torr', 'man', 1, 4), ('P_torr_e', 'exp', 0, 0),
          ('P_ratio', 'man', 1, 4), ('P_ratio_e', 'exp', 0, 0),
          ('rho', 'man', 1, 4), ('rho_e', 'exp', 0, 0),
          ('rho_ratio', 'man', 1, 4), ('rho_ratio_e', 'exp', 0, 0)],
    'II': [('alt1', 'int', None, 0), ('alt2', 'int', None, 0), ('g', 'fix', 1, 4),
           ('Hp', 'var', None, 1), ('n', 'man', 1, 4), ('n_e', 'exp', 0, 0),
           ('V', 'fix', 3, 2), ('nu', 'man', 1, 4), ('nu_e', 'exp', 0, 0),
           ('L', 'man', 1, 4), ('L_e', 'exp', 0, 0), ('M', 'fix', 2, 3)],
    'III': [('alt1', 'int', None, 0), ('alt2', 'int', None, 0), ('Cs', 'fix', 3, 2),
            ('mu', 'man', 1, 4), ('mu_e', 'exp', 0, 0),
            ('mu_ratio', 'man', 1, 4), ('mu_ratio_e', 'exp', 0, 0),
            ('eta', 'man', 1, 4), ('eta_e', 'exp', 0, 0),
            ('eta_ratio', 'man', 1, 4), ('eta_ratio_e', 'exp', 0, 0),
            ('kt', 'man', 1, 4), ('kt_e', 'exp', 0, 0),
            ('kt_ratio', 'man', 1, 4), ('kt_ratio_e', 'exp', 0, 0)],
}

TEMPLATE = {
    'I': [342, 513, 667, 820, 973, 1144, 1229, 1398, 1484, 1654, 1739, 1910, 1994, 2165, 2249],
    'II': [507, 678, 832, 986, 1139, 1208, 1360, 1513, 1582, 1736, 1804, 1958],
    'III': [475, 646, 800, 953, 1021, 1174, 1241, 1394, 1462, 1615, 1681, 1837, 1905, 2057, 2124],
}

CONF = str.maketrans({'S': '5', 's': '5', 'O': '0', 'o': '0', 'D': '0', 'Q': '0',
                      'l': '1', 'I': '1', 'i': '1', '|': '1', '!': '1', ']': '1',
                      '[': '1', 'B': '8', 'Z': '2', 'z': '2', 'g': '9', 'q': '9',
                      'G': '6', 'A': '4', 'T': '7', 'b': '6', '?': '7', '}': '1',
                      ')': '1', '(': '1', 'J': '1', 'j': '1', 'U': '0', 'u': '0'})
POINTLIKE = set('.,:;e\'`c·')


def page_table(pdfpage):
    if 65 <= pdfpage <= 88:
        return 'I'
    if 89 <= pdfpage <= 112:
        return 'II'
    if 113 <= pdfpage <= 130:
        return 'III'
    return None


def page_kind(pdfpage):
    """'geom' if first altitude column is Z, 'geop' if H."""
    # Tables alternate: even printed page = geopotential (pages 65,67,...)
    # determined from headers: 65 geop, 66 geom, ... up to 82; 83-88 geom.
    if pdfpage in range(83, 89) or pdfpage in range(107, 113):
        return 'geom'
    return 'geop' if pdfpage % 2 == 1 else 'geom'


def read_words(tsv, scale=1.0):
    words = []
    with open(tsv, newline='') as f:
        r = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        hdr = next(r)
        for row in r:
            if len(row) < 12 or row[0] != '5':
                continue
            txt = row[11].strip()
            if not txt:
                continue
            l, t, w, h = [int(round(int(v) / scale)) for v in row[6:10]]
            words.append(dict(text=txt, l=l, t=t, r=l + w, b=t + h,
                              yc=t + h / 2, conf=float(row[10])))
    return words


def rows_of(words, ytol=11):
    words = sorted(words, key=lambda w: w['yc'])
    rows = []
    for w in words:
        if rows and abs(w['yc'] - rows[-1]['yc']) < ytol:
            rows[-1]['w'].append(w)
            n = len(rows[-1]['w'])
            rows[-1]['yc'] = (rows[-1]['yc'] * (n - 1) + w['yc']) / n
        else:
            rows.append(dict(yc=w['yc'], w=[w]))
    for r in rows:
        r['w'].sort(key=lambda w: w['l'])
        # merge sign-only words with the following word (exponent "+ 2")
        merged = []
        for w in r['w']:
            if merged and re.fullmatch(r'[+\-=«*~—_tf]', merged[-1]['text']) and \
                    w['l'] - merged[-1]['r'] < 45:
                m = merged[-1]
                m['text'] = m['text'] + ' ' + w['text']
                m['r'] = w['r']
                m['conf'] = min(m['conf'], w['conf'])
            else:
                merged.append(dict(w))
        r['w'] = merged
    return rows


def is_data_row(r):
    if len(r['w']) < 4:
        return False
    a = r['w'][0]['text'].translate(CONF)
    return re.fullmatch(r'-?\d{1,6}', a.replace(',', '')) is not None and r['w'][0]['l'] < 600


def anchors_of(rows, gap=22, minc=4):
    rights = sorted(w['r'] for r in rows for w in r['w'])
    groups = []
    for x in rights:
        if groups and x - groups[-1][-1] <= gap:
            groups[-1].append(x)
        else:
            groups.append([x])
    return [sum(g) / len(g) for g in groups if len(g) >= minc]


def parse_num(raw, kind, idig, dec, signed=False):
    s = raw.strip().replace(' ', '')
    neg = signed and s.startswith(('-', '~', '—', '_', '='))
    if not signed:
        s = s.lstrip('-~—_=«*+')
    s2 = s.lstrip('-~—_=')
    s2 = s2.translate(CONF)
    if kind == 'int':
        d = re.sub(r'[^0-9]', '', s.translate(CONF))
        if not d:
            return None
        return ('-' if neg else '') + d
    # find point
    chars = list(s2)
    # normalize point-like chars
    pts = [i for i, c in enumerate(chars) if c in POINTLIKE]
    digs = ''.join(c for c in chars if c.isdigit())
    if len(pts) == 1 and all(c.isdigit() or i == pts[0] for i, c in enumerate(chars)):
        p = pts[0]
        ip, fp = ''.join(chars[:p]), ''.join(chars[p + 1:])
        if (len(fp) == dec or (kind == 'man' and len(fp) == dec + 1)) and (idig is None or len(ip) == idig):
            return ('-' if neg else '') + ip + '.' + fp
        return None
    if not all(c.isdigit() for c in chars):
        return None
    if idig is not None:
        if len(digs) == idig + dec + 1:   # point misread as a digit
            return ('-' if neg else '') + digs[:idig] + '.' + digs[idig + 1:]
        if len(digs) == idig + dec:      # point dropped
            return ('-' if neg else '') + digs[:idig] + '.' + digs[idig:]
        return None
    return None


def parse_exp(raw):
    s = raw.strip()
    s = s.replace('—', '-').replace('=', '-').replace('~', '-').replace('_', '-')
    s = s.replace('«', '+').replace('*', '+')
    s = s.replace(' ', '')
    s = s.translate(CONF)
    m = re.fullmatch(r'([+\-])(\d{1,2})', s)
    if not m:
        return None
    return int(m.group(2)) * (1 if m.group(1) == '+' else -1)


def parse_page(tsv, pdfpage, scale=1.0):
    tab = page_table(pdfpage)
    spec = TABLES[tab]
    words = read_words(tsv, scale)
    rows = [r for r in rows_of(words) if is_data_row(r)]
    for r in rows:
        r['w'] = [w for w in r['w'] if w['l'] < 2420]
    anchors = anchors_of(rows)
    ref = TEMPLATE[tab]
    best = None
    for d in range(-80, 81):
        cost = sum(min(abs(a - (x + d)) for x in ref) ** 0.5 for a in anchors)
        if best is None or cost < best[0]:
            best = (cost, d)
    anchors = [x + best[1] for x in ref]
    out = []
    ok = True
    for r in rows:
        cells = {}
        for w in r['w']:
            j = min(range(len(anchors)), key=lambda k: abs(anchors[k] - w['r']))
            if abs(anchors[j] - w["r"]) > 45:
                continue
            cells.setdefault(j, []).append(w)
        rec = dict(page=pdfpage, table=tab, kind=page_kind(pdfpage), y=round(r['yc']))
        for j, (name, kind, idig, dec) in enumerate(spec):
            ws = cells.get(j, [])
            raw = ' '.join(w['text'] for w in ws)
            rec[name + '_raw'] = raw
            if not raw:
                rec[name] = ''
                continue
            if kind == 'exp':
                v = parse_exp(raw)
            else:
                v = parse_num(raw, kind, idig, dec, signed=name in ('t', 'alt1', 'alt2'))
            rec[name] = '' if v is None else v
            if ws:
                rec[name + '_box'] = '%d,%d,%d,%d' % (min(w['l'] for w in ws), min(w['t'] for w in ws),
                                                     max(w['r'] for w in ws), max(w['b'] for w in ws))
        out.append(rec)
    return out, anchors, ok


def main(ocr_dir, out_csv, pages=None, scale=1.0):
    allrecs = []
    fields = set()
    for fn in sorted(os.listdir(ocr_dir)):
        m = re.match(r'p(\d{3})\.tsv$', fn)
        if not m:
            continue
        pg = int(m.group(1))
        if pages and pg not in pages:
            continue
        if page_table(pg) is None:
            continue
        recs, anchors, ok = parse_page(os.path.join(ocr_dir, fn), pg, scale)
        if not ok:
            print('page', pg, 'anchor count', len(anchors), 'expected', len(TABLES[page_table(pg)]),
                  [round(a) for a in anchors], file=sys.stderr)
        allrecs.extend(recs)
        for r in recs:
            fields.update(r.keys())
    fields = sorted(fields)
    with open(out_csv, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in allrecs:
            w.writerow(r)
    print('rows', len(allrecs))


if __name__ == '__main__':
    pages = None
    if len(sys.argv) > 3:
        a, b = map(int, sys.argv[3].split('-'))
        pages = set(range(a, b + 1))
    scale = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    main(sys.argv[1], sys.argv[2], pages, scale)
