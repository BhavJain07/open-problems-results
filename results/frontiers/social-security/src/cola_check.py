import re, glob, sys
from fractions import Fraction as F
ROOT=sys.argv[1]
def frtext(f):
    t=open(f,encoding='utf-8',errors='replace').read()
    t=re.sub(r'<[^>]*>','',t); t=re.sub(r'\[\[Page \d+\]\]',' ',t); return re.sub(r'\s+',' ',t)
cpi={}
announced={}
for f in sorted(glob.glob(ROOT+'/dl/fr/*.txt')):
    if 'list' in f or 'search' in f: continue
    tx=frtext(f)
    for m in re.finditer(r'(?:for )?(January|February|March|April|May|June|July|August|September|October|November|December) (\d{4}),? (?:was |is |of )?(\d{2,3}\.\d{1,3})(?!\d)',tx):
        cpi.setdefault((int(m.group(2)),m.group(1)),set()).add(m.group(3))
    m=re.search(r'(\d+\.\d) percent cost-of-living increase|cost-of-living (?:benefit )?increase (?:is|of) (\d+\.\d) percent',tx)
    y=re.search(r'Determinations for (?:the Year )?(\d{4})|(\d{4}) Cost-of-Living',tx)
    Y=int(y.group(1) or y.group(2))
    if m: announced.setdefault(Y-1,set()).add(m.group(1) or m.group(2))
    if re.search(r'no cost-of-living increase',tx): announced.setdefault(Y-1,set()).add('0.0')
conf={k:v for k,v in cpi.items() if len(v)>1}
print('CPI months with conflicting values across notices:',conf)
def q3(y):
    v=[cpi.get((y,mn)) for mn in ('July','August','September')]
    if any(x is None for x in v): return None
    return [sorted(x)[0] for x in v]
def rh(x,d):
    q=F(1,10**d); return F(int(x/q+F(1,2)))*q
# last computation quarter: previous year with COLA>0
years=sorted(announced)
prevcq=None
print('year announced  reg(rounded-mean)  statute(exact-mean)  exact%%  margin-to-boundary(pp)')
for y in range(1995,2027):
    a=announced.get(y)
    cur=q3(y)
    base=q3(prevcq) if prevcq else None
    if cur and base:
        dec=max(len(s.split('.')[1]) for s in cur)
        mc=rh(sum(F(s) for s in cur)/3,dec); mb=rh(sum(F(s) for s in base)/3,max(len(s.split('.')[1]) for s in base))
        ec=sum(F(s) for s in cur)/3; eb=sum(F(s) for s in base)/3
        reg=(mc/mb-1)*100; st=(ec/eb-1)*100
        r1=rh(reg,1) if reg>0 else F(0); r2=rh(st,1) if st>0 else F(0)
        frac=(st*10)-int(st*10)
        print(y, a, f'{float(r1):.1f}', f'{float(r2):.1f}', f'{float(st):.5f}', f'{float(abs(frac-F(1,2))/10):.5f}', 'DIFF' if r1!=r2 else '', 'ANN-MISMATCH' if a and f'{float(r1):.1f}' not in a else '')
    else:
        print(y,a,'(CPI data incomplete in notices)')
    if a and any(float(x)>0 for x in a): prevcq=y
