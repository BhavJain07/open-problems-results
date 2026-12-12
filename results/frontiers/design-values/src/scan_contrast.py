"""Contrast group for the exceedance-validated DVs: published DVs at/below the level with exactly
one incomplete year whose deficient quarter has 1-49 % capture (max test barred) and whose own
statistic is AT/BELOW the level. App. N (literal reading) says these are invalid."""
import re, sys
def load(p):
    rows=[l.rstrip('\n').split('\t') for l in open(p,encoding='utf-8')]
    k=[i for i,r in enumerate(rows) if 'AQS Site ID' in [c.strip() for c in r]][0]
    return [c.strip() for c in rows[k]],[r for r in rows[k+1:] if len(r)>20]
def fl(x):
    try: return float(x)
    except: return None
tot={'valid':0,'invalid':0}
for f in sys.argv[1:]:
    h,R=load(f); ix={c:i for i,c in enumerate(h)}
    ann='Annual Mean' in ' '.join(h); lev=9.0 if ann else 35.0
    stat='Annual Mean Value (µg/m3)' if ann else '98th Percentile Value (µg/m3)'
    yrs=sorted(set(re.findall(r'(20\d\d) Q1 Data Completeness',' '.join(h))))
    vc=[i for i,c in enumerate(h) if c.startswith('Valid')][0]; ic=[i for i,c in enumerate(h) if c.startswith('Invalid')][0]
    for r in R:
        v=fl(r[vc]); iv=fl(r[ic]); d=v if v is not None else iv
        if d is None or d>lev: continue
        comp={y:[fl(r[ix[f'{y} Q{k} Data Completeness (%)']]) for k in range(1,5)] for y in yrs}
        inc=[y for y in yrs if any(c is None or c<75 for c in comp[y])]
        if len(inc)!=1: continue
        y=inc[0]
        if not any(c is not None and 0<c<50 for c in comp[y]): continue
        if any(c is None for c in comp[y]): continue
        if ann:
            cn=[fl(r[ix[f'{y} Q{k} Creditable Sample Count']]) for k in range(1,5)]
            if any(c is None or c<11 for c in cn): continue
        st=fl(r[ix[f'{y} {stat}']])
        if st is None or st>lev: continue
        tot['valid' if v is not None else 'invalid']+=1
print('contrast group (incomplete-year statistic <= level):',tot)
