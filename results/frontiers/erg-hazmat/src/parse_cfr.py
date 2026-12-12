"""Parse the 49 CFR 172.101 Hazardous Materials Table from eCFR XML.

Usage: python -I parse_cfr.py ecfr.xml out.tsv
Rows without a description or ID (packing-group continuation rows) inherit
them from the preceding entry.  Italic 'see' cross-references are kept with
kind='see' and no ID.
"""
import sys, re, html, csv

src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
body = s  # all 14-cell rows (eCFR markup differs between dates)
rows = re.findall(r'<TR>(.*?)</TR>', body, flags=re.S)

def clean(x):
    x = re.sub(r'<br\s*/?>(</br>)?', ' ', x)
    x = re.sub(r'<[^>]+>', '', x)
    x = html.unescape(x)
    return re.sub(r'\s+', ' ', x).strip()

def italic_see(td):
    return bool(re.search(r'<E T="03">[^<]*\bsee\b', td))

F = ['sym', 'desc', 'cls', 'id', 'pg', 'labels', 'sp', 'p8a', 'p8b', 'p8c', 'q9a', 'q9b', 'v10a', 'v10b']
recs, last = [], None
for i, tr in enumerate(rows):
    tds = re.findall(r'<TD[^>]*>(.*?)</TD>', tr, flags=re.S)
    if len(tds) != 14:
        continue
    vals = [clean(t) for t in tds]
    r = dict(zip(F, vals))
    r['row'] = i
    r['kind'] = 'see' if italic_see(tds[1]) else 'entry'
    if r['kind'] == 'entry' and not r['desc'] and not r['id'] and last is not None:
        # continuation row (another packing group of the same entry)
        r['desc'], r['id'], r['sym'] = last['desc'], last['id'], r['sym'] or last['sym']
        if not r['cls']:
            r['cls'] = last['cls']
        r['cont'] = 1
    else:
        r['cont'] = 0
    if r['kind'] == 'entry' and r['desc']:
        last = r
    recs.append(r)

with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['row', 'kind', 'cont'] + F, delimiter='\t')
    w.writeheader()
    for r in recs:
        w.writerow(r)
ents = [r for r in recs if r['kind'] == 'entry']
ids = {r['id'] for r in ents if r['id']}
print(len(recs), 'rows;', len(ents), 'entries;', len(ids), 'distinct IDs;',
      sum(1 for r in ents if not r['id']), 'entries without ID')
