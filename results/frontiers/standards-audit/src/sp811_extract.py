"""Extract SP 811 (2008) Appendix B.8/B.9 rows from pdftohtml -xml output.
Usage: python3 -I sp811_extract.py sp811_b.xml out.json"""
import sys, re, json, html
import xml.etree.ElementTree as ET

src, out = sys.argv[1], sys.argv[2]
raw = open(src, encoding='utf-8', errors='replace').read()
root = ET.fromstring(raw.encode('utf-8'))
rows = []
section = None
for page in root.iter('page'):
    pno = int(page.get('number'))
    items = []
    for t in page.iter('text'):
        txt = ''.join(t.itertext())
        bold = t.find('b') is not None
        items.append(dict(top=int(t.get('top')), left=int(t.get('left')), h=int(t.get('height')), txt=txt, bold=bold))
    big = [i for i in items if i['h'] >= 14]
    small = [i for i in items if i['h'] < 14]
    lines = {}
    cur = None
    for i in sorted(big, key=lambda x: x['top']):
        if cur is None or i['top'] - cur > 4:
            cur = i['top']
        lines.setdefault(cur, []).append(dict(i, kind=''))
    tops = sorted(lines)
    for i in small:
        # superscript sits ~2 above baseline item top; subscript ~7 below
        best = None
        for T in tops:
            d = i['top'] - T
            if 0 < d <= 4 and i['h'] >= 14: d = 0
            if -4 <= d <= -1: k = '^'
            elif 5 <= d <= 9: k = '_'
            elif d == 0: k = ''
            else: continue
            if best is None or abs(d) < abs(best[1]): best = (T, d, k)
        if best is None:
            continue
        lines[best[0]].append(dict(i, kind=best[2]))
    for T in sorted(lines):
        segs = sorted(lines[T], key=lambda x: x['left'])
        s = ''
        boldnum = False
        for g in segs:
            tx = g['txt']
            if g['kind'] and tx.strip():
                s += g['kind'] + '{' + tx.strip() + '}'
            else:
                s += tx
            if g['bold'] and re.search(r'\d', tx):
                boldnum = True
        s = html.unescape(s)
        if re.search(r'B\.8\s+Factors for units listed alph', s): section = 'B.8'
        if re.search(r'B\.9\s+Factors for units listed by kind', s): section = 'B.9'
        rows.append(dict(page=pno, top=T, text=s, boldnum=boldnum, section=section))
json.dump(rows, open(out, 'w'), indent=0)
print(len(rows))
