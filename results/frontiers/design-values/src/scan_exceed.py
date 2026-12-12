"""Find published EPA PM2.5 design values that are VALID and AT OR BELOW the level although
one year is incomplete and the maximum-quarterly-value substitution test is unavailable
(some deficient quarter < 50 % capture). Under App. N the only route to validity is then the
clause 'years ... shall also be considered valid if the resulting annual mean / 98th percentile
... is greater than the level' (4.1(b), 4.2(b)), or Administrator discretion (4.1(d), 4.2(d)).
Prints one line per instance with exact recomputation of the DV from the published annual stats."""
import sys, re
from fractions import Fraction as F
def load(p):
    rows=[l.rstrip('\n').split('\t') for l in open(p,encoding='utf-8')]
    k=[i for i,r in enumerate(rows) if 'AQS Site ID' in [c.strip() for c in r]][0]
    return [c.strip() for c in rows[k]],[r for r in rows[k+1:] if len(r)>20]
def fl(x):
    try: return float(x)
    except: return None
def rhu(x,q):  # round half up to multiple q (exact)
    from math import floor
    return F(floor(F(x)/q+F(1,2)))*q
for path in sys.argv[1:]:
    h,R=load(path); ix={n:i for i,n in enumerate(h)}
    ann='Annual Mean Value (µg/m3)' in ' '.join(h)
    stat='Annual Mean Value (µg/m3)' if ann else '98th Percentile Value (µg/m3)'
    lev=F(9) if ann else F(35); q=F(1,10) if ann else F(1)
    yrs=sorted(set(re.findall(r'(20\d\d) Q1 Data Completeness',' '.join(h))))
    vcol=[i for i,n in enumerate(h) if n.startswith('Valid')][0]
    for r in R:
        v=fl(r[vcol])
        if v is None or F(str(v))>lev: continue
        comp={y:[fl(r[ix[f'{y} Q{k} Data Completeness (%)']]) for k in range(1,5)] for y in yrs}
        cn={y:[fl(r[ix[f'{y} Q{k} Creditable Sample Count']]) for k in range(1,5)] for y in yrs}
        s={y:r[ix[f'{y} {stat}']] for y in yrs}
        inc=[y for y in yrs if any(c is None or c<75 for c in comp[y])]
        if not inc: continue
        if all(c is not None and c>=50 for y in yrs for c in comp[y]): continue  # max test available
        sv=[F(s[y]) for y in yrs if s[y] not in ('',None)]
        dv=sum(sv)/len(sv)
        for y in inc:
            st=F(s[y]) if s[y] else None
            print(('ANNUAL' if ann else '24HR'),'|',path.split('/')[-1],'|',r[ix['AQS Site ID']],'|',r[ix['Local Site Name']].strip()[:28],
                  '| DV',v,'recomputed',float(rhu(dv,q)),'(exact %.4f)'%float(dv),'| incomplete',y,'stat %.4f'%float(st) if st else None,
                  '| >level unrounded',st is not None and st>lev,'| rounded',float(rhu(st,q)) if st else None,
                  '| capture',comp[y],'| creditable',cn[y])
