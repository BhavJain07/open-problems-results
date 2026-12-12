"""Scan EPA's published 2023-2025 PM2.5 site-level design values (Tables 5a/5b) for
(1) valid DVs at or below the level whose validity can only come from the App. N clause that
validates an incomplete year by its own exceedance (max-substitution test unavailable because a
deficient quarter has <50% capture), and (2) consistency of the 'Complete Quarters' column."""
import sys, re
def load(p):
    rows=[l.rstrip('\n').split('\t') for l in open(p,encoding='utf-8')]
    k=[i for i,r in enumerate(rows) if 'AQS Site ID' in r][0]
    h=[c.strip() for c in rows[k]]; return h,[r for r in rows[k+1:] if len(r)>20]
def f(x):
    try: return float(x)
    except: return None
for path,stat,lev in [(sys.argv[1],'Annual Mean Value (µg/m3)',9.0),(sys.argv[2],'98th Percentile Value (µg/m3)',35.0)]:
    h,R=load(path); ix={n:i for i,n in enumerate(h)}
    yrs=sorted(set(re.findall(r'(20\d\d) Q1 Data Completeness',' '.join(h))))
    vcol=[i for i,n in enumerate(h) if n.startswith('Valid')][0]; icol=[i for i,n in enumerate(h) if n.startswith('Invalid')][0]
    print('=====',path,'sites',len(R))
    mism=0; inval_und=0
    for r in R:
        v=f(r[vcol]); iv=f(r[icol]); s=[f(r[ix[f'{y} {stat}']]) for y in yrs]
        cq=[f(r[ix[f'{y} Complete Quarters']]) for y in yrs]
        comp=[[f(r[ix[f'{y} Q{q} Data Completeness (%)']]) for q in range(1,5)] for y in yrs]
        calc=[sum(1 for c in yy if c is not None and c>=75) for yy in comp]
        if [int(c) if c is not None else None for c in cq]!=calc:
            mism+=1
            if mism<=6: print('  complete-quarters column differs from count of quarters >=75%:',r[ix['AQS Site ID']],'reported',cq,'counted',calc,'comp',comp)
        incy=[i for i in range(3) if calc[i]<4]
        maxtest_ok=all((c is None or c>=50) for yy in comp for c in yy)
        if v is not None and v<=lev and incy and not maxtest_ok:
            print('  VALID ATTAINING DV via exceedance-validated incomplete year:',r[ix['AQS Site ID']],r[ix['Local Site Name']],'DV',v,stat,s,'comp',comp)
        if v is None and iv is not None and iv<=lev: inval_und+=1
    print('  complete-quarter mismatches:',mism,' invalid DVs at/below level (undetermined):',inval_und)
