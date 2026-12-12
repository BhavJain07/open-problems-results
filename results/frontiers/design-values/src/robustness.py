"""For each published attaining annual DV that rests on an exceedance-validated incomplete year,
compute how far above the measured quarter mean the MISSING days of the deficient quarter would
have to average for the DV to round above 9.0 (i.e. reach 9.05). Exact rationals; the number of
scheduled days s is recovered from the published capture rate (all s consistent with it shown)."""
import re, sys
from fractions import Fraction as F
from math import floor
def rhu(x,q): return floor(F(x)/q+F(1,2))*q
def load(p):
    rows=[l.rstrip('\n').split('\t') for l in open(p,encoding='utf-8')]
    k=[i for i,r in enumerate(rows) if 'AQS Site ID' in [c.strip() for c in r]][0]
    return [c.strip() for c in rows[k]],[r for r in rows[k+1:] if len(r)>20]
for f in sys.argv[1:]:
    h,R=load(f); ix={c:i for i,c in enumerate(h)}
    yrs=sorted(set(re.findall(r'(20\d\d) Q1 Data Completeness',' '.join(h))))
    vc=[i for i,c in enumerate(h) if c.startswith('Valid')][0]
    for r in R:
        v=r[vc].strip()
        if not v or F(v)>9: continue
        comp={y:[r[ix[f'{y} Q{k} Data Completeness (%)']].strip() for k in range(1,5)] for y in yrs}
        inc=[y for y in yrs if any((not c) or F(c)<75 for c in comp[y])]
        if len(inc)!=1: continue
        y=inc[0]
        if not any(c and F(c)<50 for c in comp[y]): continue
        means=[F(r[ix[f'{yy} Annual Mean Value (µg/m3)']]) for yy in yrs]
        dv=sum(means)/3
        need_dv=F(905,100)-dv           # increase of the unrounded DV needed to round to 9.1
        need_mean=3*need_dv             # increase of year-y annual mean
        need_q=4*need_mean              # increase of the deficient quarter's mean
        for q in range(1,5):
            c=comp[y][q-1]
            if c and F(c)<50:
                cn=int(F(r[ix[f'{y} Q{q} Creditable Sample Count']]))
                qm=F(r[ix[f'{y} Q{q} Mean Value (µg/m3)']])
                ss=[s for s in range(cn,93) if rhu(F(100*cn,s),1)==int(F(c))]
                outs=[]
                for s in ss:
                    miss=s-cn
                    # new quarter mean (cn*qm + miss*X)/s = qm + miss*(X-qm)/s
                    excess=need_q*s/miss
                    outs.append((s,miss,float(excess)))
                print(f"{f.split('/')[-1]} {r[ix['AQS Site ID']]} {r[ix['Local Site Name']].strip()[:24]}: DV {float(dv):.4f}"
                      f" (pub {v}); {y} Q{q}: {cn} creditable, capture {c}%, quarter mean {float(qm):.3f};"
                      f" missing days must average >= quarter mean + {min(o[2] for o in outs):.3f}..{max(o[2] for o in outs):.3f}"
                      f" ug/m3 (s={ss[0]}..{ss[-1]}) for the DV to round to 9.1")
