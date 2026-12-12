"""Extract tables (with underline = exact flags) from HB 44 Appendix C .docx.
Usage: python3 hb44_extract.py file.docx out.json"""
import sys, zipfile, json, re
import xml.etree.ElementTree as ET
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
z = zipfile.ZipFile(sys.argv[1])
root = ET.fromstring(z.read('word/document.xml'))
body = root.find(W + 'body')
def para_text(p):
    out = []
    for r in p.iter(W + 'r'):
        rpr = r.find(W + 'rPr')
        ul = rpr is not None and rpr.find(W + 'u') is not None and rpr.find(W + 'u').get(W + 'val', 'single') != 'none'
        sup = rpr is not None and rpr.find(W + 'vertAlign') is not None and rpr.find(W + 'vertAlign').get(W + 'val') == 'superscript'
        for t in r:
            if t.tag == W + 't':
                txt = t.text or ''
                if sup: txt = '^{' + txt + '}'
                if ul and txt.strip(): txt = '_[' + txt + ']_'
                out.append(txt)
            elif t.tag == W + 'tab':
                out.append('\t')
    s = ''.join(out)
    s = s.replace(']__[', '')
    return s
tables = []
heading = None
for el in body:
    if el.tag == W + 'p':
        t = para_text(el).strip()
        if t: heading = t
    elif el.tag == W + 'tbl':
        rows = []
        for tr in el.iter(W + 'tr'):
            cells = []
            for tc in tr.findall(W + 'tc'):
                cells.append([para_text(p) for p in tc.findall(W + 'p')])
            rows.append(cells)
        tables.append(dict(heading=heading, rows=rows))
json.dump(tables, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(len(tables))
