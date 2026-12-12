"""Extract ERG2024 Table 2 (water-reactive materials producing TIH gases).

Usage: python -I extract_t2.py table2_layout.txt OUTDIR
Each entry line: ID GUIDE NAME ... GASES (gases are the trailing tokens drawn from
the table's own legend).  Wrapped name lines (no leading ID) are appended.
"""
import sys, re, csv

GASES = {'Br2', 'Cl2', 'HBr', 'HCl', 'HCN', 'HF', 'HI', 'H2S', 'NH3', 'NO2', 'PH3', 'SO2'}
txt = open(sys.argv[1], encoding='utf-8').read()
rows = []
stop = False
for line in txt.split('\n'):
    if 'Chemical Symbols' in line:
        stop = True
    if re.match(r'\s*ID\s+Guide', line) or 'TABLE 2 -' in line:
        stop = False
        continue
    if stop:
        continue
    m = re.match(r'\s*(\d{4})\s+(\d{3}P?)\s+(.*)$', line)
    if m:
        toks = m.group(3).split()
        gases = []
        while toks and toks[-1] in GASES:
            gases.insert(0, toks.pop())
        rows.append(dict(id=m.group(1), guide=m.group(2), name=' '.join(toks), gases=' '.join(gases)))
    elif rows and line.strip() and not re.search(r'TABLE 2|Page \d+|Use this list|Materials Which|Gas\(es\)|No\.|PIH in the US', line):
        toks = line.split()
        gases = []
        while toks and toks[-1] in GASES:
            gases.insert(0, toks.pop())
        rows[-1]['name'] += ' ' + ' '.join(toks)
        if gases:
            rows[-1]['gases'] = (rows[-1]['gases'] + ' ' + ' '.join(gases)).strip()
with open(f'{sys.argv[2]}/table2.tsv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['id', 'guide', 'name', 'gases'], delimiter='\t')
    w.writeheader(); [w.writerow(r) for r in rows]
print(len(rows), 'rows;', sum(1 for r in rows if not r['gases']), 'without gas')
