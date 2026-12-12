import csv, re, unicodedata

def norm_name(s):
    s = unicodedata.normalize('NFKC', s)
    s = s.replace('‑', '-').replace('‐', '-').replace('“', '"').replace('”', '"').replace('’', "'").replace('‘', "'")
    s = re.sub(r'(\w)- (\w)', r'\1-\2', s)   # line-break hyphen spacing
    s = re.sub(r'\s+', ' ', s).strip()
    s = s.replace(' ,', ',').replace('n. o. s.', 'n.o.s.')
    return s

def load_tsv(path):
    return list(csv.DictReader(open(path, encoding='utf-8'), delimiter='\t'))

def write_tsv(path, rows, fields):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter='\t', extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow(r)
