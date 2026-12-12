"""Scan EPA 2023-2025 PM2.5 site-level DV tables for validity paths that are only possible
through the 'incomplete year validated by its own exceedance' clauses of App. N 4.1(b)/4.2(b)."""
import sys, csv
def load(p):
    rows=[l.rstrip('\n').split('\t') for l in open(p,encoding='utf-8')]
    h=rows[3]; return h,[r for r in rows[4:] if len(r)>20]
def f(x):
    try: return float(x)
    except: return None
h,R=load(sys.argv[1])  # 24-hr
ix={n:i for i,n in enumerate(h)}
def col(pref):
    return [i for i,n in enumerate(h) if n.startswith(pref)]
vcol=[i for i,n in enumerate(h) if n.startswith('Valid')][0]; icol=[i for i,n in enumerate(h) if n.startswith('Invalid')][0]
print('24-hr sites',len(R))
yrs=['2023','2024','2025']
n=0
for r in R:
    v=f(r[vcol]); iv=f(r[icol])
    p98=[f(r[ix[y+' 98th Percentile Value (µg/m3)']]) for y in yrs]
    cq=[f(r[ix[y+' Complete Quarters']]) for y in yrs]
    comp=[[f(r[ix[f'{y} Q{q} Data Completeness (%)']]) for q in range(1,5)] for y in yrs]
    cn=[f(r[ix[y+' Creditable Sample Count']]) for y in yrs]
    if v is not None and v<=35 and any(c is not None and c<4 for c in cq):
        lowq=any(c is not None and c<50 for yy in comp for c in yy)
        tag='NO_MAXTEST(<50%)' if lowq else 'maxtest-possible'
        print('VALID<=35 w/ incomplete yr',tag,r[ix['AQS Site ID']],r[ix['Local Site Name']][:30],'DV',v,'p98',p98,'cq',cq,'cn',cn,'comp',comp)
        n+=1
print('count',n)
