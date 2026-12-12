"""EPA PM2.5 DV tables: DVs (valid or invalid) printed for site-periods in which one year has no
annual statistic at all; check whether the printed DV equals the mean of the available years
(App. N Eq. 3 / Eq. 4 average three annual values)."""
import sys, re
from fractions import Fraction as F
from math import floor
def rhu(x,q): return floor(F(x)/q+F(1,2))*q
for path in sys.argv[1:]:
    rows=[l.rstrip('\n').split('\t') for l in open(path,encoding='utf-8')]
    k=[i for i,r in enumerate(rows) if 'AQS Site ID' in [c.strip() for c in r]][0]
    h=[c.strip() for c in rows[k]]; R=[r for r in rows[k+1:] if len(r)>20]; ix={n:i for i,n in enumerate(h)}
    ann='Annual Mean Value (µg/m3)' in ' '.join(h)
    stat='Annual Mean Value (µg/m3)' if ann else '98th Percentile Value (µg/m3)'; q=F(1,10) if ann else F(1)
    yrs=sorted(set(re.findall(r'(20\d\d) Q1 Data Completeness',' '.join(h))))
    vc=[i for i,n in enumerate(h) if n.startswith('Valid')][0]; ic=[i for i,n in enumerate(h) if n.startswith('Invalid')][0]
    nv=ni=match=0
    for r in R:
        s=[r[ix[f'{y} {stat}']].strip() for y in yrs]
        if all(s) or not any(s): continue
        v=r[vc].strip(); iv=r[ic].strip(); d=v or iv
        if not d: continue
        av=[F(x) for x in s if x]
        m=rhu(sum(av)/len(av),q)
        ok = F(d)==m
        match+=ok
        if v: nv+=1; print('VALID', path.split('/')[-1], r[ix['AQS Site ID']], r[ix['Local Site Name']].strip()[:25], 'DV', d, 'stats', s, 'mean-of-available', float(m), ok)
        else: ni+=1
    print(path.split('/')[-1], 'DVs printed with a missing year: valid',nv,'invalid',ni,'equal to mean of available years:',match)
