"""Ozone (App. U) EPA 2023-2025 site table: check validity vs. the displayed completeness numbers,
looking for boundary cases where the rounding of percentages matters."""
import sys
rows=[l.rstrip('\n').split('\t') for l in open(sys.argv[1],encoding='utf-8')]
k=[i for i,r in enumerate(rows) if 'AQS Site ID' in r][0]; h=[c.strip() for c in rows[k]]; R=[r for r in rows[k+1:] if len(r)>15]
ix={n:i for i,n in enumerate(h)}
def fl(x):
    try: return float(x)
    except: return None
vc=[i for i,n in enumerate(h) if n.startswith('Valid')][0]; ic=[i for i,n in enumerate(h) if n.startswith('Invalid')][0]
avgc=[i for i,n in enumerate(h) if 'Average Data Completeness' in n][0]
yc=[i for i,n in enumerate(h) if n.endswith('Data Completeness (%)') and 'Average' not in n]
fc=[i for i,n in enumerate(h) if '4th Highest' in n]
from collections import Counter
c=Counter()
for r in R:
    v=fl(r[vc]); iv=fl(r[ic]); a=fl(r[avgc]); ys=[fl(r[i]) for i in yc]; f4=[fl(r[i]) for i in fc]
    dv=v if v is not None else iv
    if dv is None: continue
    le = dv<=0.0705
    if None in ys: c['missing-year']+=1; continue
    m=sum(ys)/3
    ok = m>=90 and min(ys)>=75
    okr = a is not None and a>=90 and min(ys)>=75
    if le:
        c[('valid' if v is not None else 'invalid', 'meanOfDisplayed>=90&min>=75' if ok else 'fails', 'displayedAvg>=90' if okr else 'dispFails')]+=1
        if (v is not None) != ok or abs((a or 0)-m)>0.5 or (min(ys) in (74.0,75.0)) or a in (89.0,90.0):
            print('BOUNDARY', r[ix['AQS Site ID']], r[ix['Local Site Name']][:25], 'valid' if v is not None else 'INVALID', dv, 'avg', a, 'years', ys, 'mean %.3f'%m, '4th', f4)
print(c)
