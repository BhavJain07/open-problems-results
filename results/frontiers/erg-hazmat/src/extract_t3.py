"""Extract ERG2024 Table 3 (6 common TIH gases, large spills by container).

Usage: python -I extract_t3.py layout_text_of_table3_pages OUTDIR
Each data row has 14 values: isolate m, (ft), then 6 x (km, (mi)) for
day low/moderate/high wind and night low/moderate/high wind.
Container labels are taken from the text left of / above the numbers.
"""
import sys, re, csv

txt = open(sys.argv[1], encoding='utf-8').read()
OUT = sys.argv[2]
NUM = r'\(?\d+(?:\.\d+)?\+?\)?'
rows, cur_mat, pending = [], [], []
COLS = ['iso_m', 'iso_ft', 'dl_km', 'dl_mi', 'dm_km', 'dm_mi', 'dh_km', 'dh_mi',
        'nl_km', 'nl_mi', 'nm_km', 'nm_mi', 'nh_km', 'nh_mi']
page = None
last_was_row = False
for line in txt.split('\n'):
    m = re.search(r'Page (\d+)', line)
    if m:
        page = int(m.group(1))
    mats = re.findall(r'(UN\d{4}) ([^:]+): Large Spills', line)
    if mats:
        if last_was_row:
            cur_mat = []
        last_was_row = False
        for un, nm in mats:
            cur_mat.append(f'{un} {nm}')
        continue
    toks = line.split()
    nums = [t for t in toks if re.fullmatch(NUM, t)]
    label = ' '.join(t for t in toks if not re.fullmatch(NUM, t))
    if len(nums) == 14 and re.fullmatch(NUM, toks[-1]):
        lab = ' '.join(pending + ([label] if label else []))
        rows.append(dict(material=' | '.join(cur_mat), container=lab.strip(), mat_closed=False,
                         **{c: v.strip('()') for c, v in zip(COLS, nums)}))
        pending = []
        last_was_row = True
    elif line.strip() and not re.search(r'TABLE|ISOLATE|PROTECT|wind|mph|km/h|Meters|DAY|NIGHT|TRANSPORT|CONTAINER|Directions|OF SIX|means distance|Page', line):
        pending.append(line.strip())
    else:
        if 'TRANSPORT' in line or 'CONTAINER' in line:
            pending = []
# a new material block starts after each header line; fix materials: header lines precede their rows
with open(f'{OUT}/table3.tsv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['material', 'container'] + COLS, delimiter='\t', extrasaction='ignore')
    w.writeheader()
    for r in rows:
        w.writerow(r)
print(len(rows), 'rows')
