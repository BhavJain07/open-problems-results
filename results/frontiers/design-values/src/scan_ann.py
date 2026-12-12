import sys
rows=[l.rstrip('\n').split('\t') for l in open(sys.argv[1],encoding='utf-8')]
h=rows[3]; R=[r for r in rows[4:] if len(r)>20]; ix={n:i for i,n in enumerate(h)}
def f(x):
    try: return float(x)
    except: return None
vcol=[i for i,n in enumerate(h) if n.startswith('Valid')][0]; icol=[i for i,n in enumerate(h) if n.startswith('Invalid')][0]
yrs=['2023','2024','2025']; cnt={}
for r in R:
    v=f(r[vcol]); iv=f(r[icol])
    m=[f(r[ix[y+' Annual Mean Value (µg/m3)']]) for y in yrs]
    cq=[f(r[ix[y+' Complete Quarters']]) for y in yrs]
    comp=[[f(r[ix[f'{y} Q{q} Data Completeness (%)']]) for q in range(1,5)] for y in yrs]
    cn=[[f(r[ix[f'{y} Q{q} Creditable Sample Count']]) for q in range(1,5)] for y in yrs]
    inc=any(c is not None and c<4 for c in cq)
    low=any(c is not None and c<50 for yy in comp for c in yy)
    key=('valid' if v is not None else 'invalid', 'incomplete' if inc else 'complete', '<50' if low else '')
    cnt[key]=cnt.get(key,0)+1
    if v is not None and inc and low:
        print('VALID',v,'site',r[ix['AQS Site ID']],r[ix['Local Site Name']][:30],'means',m,'cq',cq,'comp',comp,'cn',cn)
    if v is None and iv is not None and iv<=9.0 and inc:
        pass
for k,c in sorted(cnt.items()): print(k,c)
