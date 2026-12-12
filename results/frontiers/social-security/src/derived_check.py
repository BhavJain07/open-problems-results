"""Recompute wage-indexed program parameters from the AWI series with statutory rounding,
and compare to every published copy: FR notices, POMS RS 00605.905/.910 charts, CFR App II/VII,
POMS indexing-chart 'maximum earnings' column."""
import json, re, glob, sys
from fractions import Fraction as F
ROOT=sys.argv[1]
A={int(k):F(v) for k,v in json.load(open(ROOT+'/data/awi.json')).items() if re.fullmatch(r'\d+\.\d\d',v)}
def rnd(x,m):   # nearest multiple of m, half up
    q=x/m; return int(q+F(1,2))*m
def bend(Y): r=A[Y-2]/A[1977]; return rnd(180*r,1),rnd(1085*r,1)
def fbend(Y): r=A[Y-2]/A[1977]; return rnd(230*r,1),rnd(332*r,1),rnd(433*r,1)
out=[]; nchk=0
def chk(what,Y,src,stated,exp):
    global nchk; nchk+=1
    if isinstance(exp,tuple): stated=tuple(stated[:len(exp)]) if isinstance(stated,(tuple,list)) else stated
    if stated!=exp: out.append((what,Y,src,stated,exp))
def cells(path):
    toks=[x.strip().replace('\u200b','') for x in open(path).read().split('|')]
    return [x for x in toks if x]
def nums(c):
    r=[F(x.replace(',','')) for x in re.findall(r'\d[\d,]*(?:\.\d+)?',c)]
    return r
def _old(c): return [F(x.replace(',','')) for x in re.findall(r'\d[\d,]*(?:\.\d+)?',c)]
toks=cells(ROOT+'/dl/poms/0300605905.txt'); n905=0; notes=[]
for i,tk in enumerate(toks):
    if re.fullmatch(r'(19|20)\d\d',tk) and i+6<len(toks) and toks[i+1].startswith('Up through'):
        Y=int(tk); c=toks[i+1:i+7]; n905+=1
        if not re.search(r'90 ?(%|percent) of AIME',c[1]): notes.append((Y,'905 cell',c[1]))
        b1,b2=bend(Y)
        u=nums(c[0])[0]; r2=nums(c[2]); k1=nums(c[3]); r3=nums(c[4]); k2=nums(c[5])
        chk('PIA bp1',Y,'POMS905',u,b1); chk('PIA row2',Y,'POMS905',tuple(r2),(b1+1,b2))
        chk('PIA c1 & 32%',Y,'POMS905',tuple(k1),(F(9,10)*b1,32,b1))
        chk('PIA row3',Y,'POMS905',r3[:1],(b2+1,))
        chk('PIA c2 & 15%',Y,'POMS905',tuple(k2),(F(9,10)*b1+F(32,100)*(b2-b1),15,b2))
        for j,cc in ((3,c[3]),(5,c[5])):
            if '%' not in cc: notes.append((Y,'905 missing %',cc))
print('POMS905 rows',n905)
toks=cells(ROOT+'/dl/poms/0300605910.txt'); n910=0
for i,tk in enumerate(toks):
    if re.fullmatch(r'(19|20)\d\d',tk) and i+8<len(toks) and toks[i+1].startswith('Up through'):
        Y=int(tk); c=toks[i+1:i+9]; n910+=1
        f1,f2,f3=fbend(Y)
        c2=F(3,2)*f1+F(272,100)*(f2-f1); c3=c2+F(134,100)*(f3-f2)
        chk('FM bp1',Y,'POMS910',nums(c[0])[0],f1)
        chk('FM row2',Y,'POMS910',tuple(nums(c[2])),(f1+F(1,10),f2))
        chk('FM k1',Y,'POMS910',tuple(nums(c[3])),(F(3,2)*f1,272,f1))
        chk('FM row3',Y,'POMS910',tuple(nums(c[4])),(f2+F(1,10),f3))
        chk('FM k2',Y,'POMS910',tuple(nums(c[5])),(c2,134,f2))
        chk('FM row4',Y,'POMS910',nums(c[6])[:1],(f3+F(1,10),))
        chk('FM k3',Y,'POMS910',tuple(nums(c[7])),(c3,175,f3))
        for cc in (c[3],c[5],c[7]):
            if '%' not in cc: notes.append((Y,'910 missing %',cc))
print('POMS910 rows',n910)
print('format notes',notes)
# CFR App II
t=open(ROOT+'/dl/law/cfr404C.txt').read().replace('\n',' ')
i=t.find('Benefit Formulas  | Year you reach'); seg=t[i:i+2000]
for m in re.finditer(r'\|\s*(19\d\d)\s*\|\s*\$?([\d,]+)\s*\|\s*\$?([\d,]+)\s*\|\s*\$?([\d,]+)',seg):
    Y=int(m.group(1)); b1,b2=bend(Y); a,b,c=[int(x.replace(',','')) for x in m.groups()[1:]]
    chk('CFR AppII bp1',Y,'CFR',a,b1); chk('CFR AppII next',Y,'CFR',b,b2-b1); chk('CFR AppII bp2',Y,'CFR',c,b2)
# FR notices: bend points, family bps, QC, base, old-law base
def frtext(f):
    t=open(f,encoding='utf-8',errors='replace').read()
    t=re.sub(r'<[^>]*>','',t); t=re.sub(r'\[\[Page \d+\]\]',' ',t); return re.sub(r'\s+',' ',t)
base={}; olb={}; qc={}
for f in sorted(glob.glob(ROOT+'/dl/fr/*.txt')):
    if 'list' in f or 'search' in f: continue
    tx=frtext(f); src='FR'+f.split('/')[-1][:10]
    m=re.search(r'Determinations for (?:the Year )?(\d{4})|(\d{4}) Cost-of-Living Increase',tx)
    Y=int(m.group(1) or m.group(2))
    for m in re.finditer(r'(?:bend points|``bend points\'\')[^$]{0,260}?in (\d{4})[^$]{0,30}?(?:will be|to be|are) \$([\d,]+) and \$([\d,]+)',tx):
        y=int(m.group(1)); b1,b2=bend(y)
        chk('PIA bp1',y,src,int(m.group(2).replace(',','')),b1); chk('PIA bp2',y,src,int(m.group(3).replace(',','')),b2)
    for m in re.finditer(r'maximum family benefits[^$]{0,260}?in (\d{4})[^$]{0,30}?(?:will be|to be|are) \$([\d,]+), \$([\d,]+),? and \$([\d,]+)',tx):
        y=int(m.group(1)); fb=fbend(y)
        for k in range(3): chk('FM bp%d'%(k+1),y,src,int(m.group(2+k).replace(',','')),fb[k])
    m=re.search(r'contribution and benefit base (?:will be|to be|is|will remain|remains) \$([\d,]+) for remuneration paid in (\d{4})',tx)
    if m: base[int(m.group(2))]=int(m.group(1).replace(',',''))
    m=re.search(r'old-law\'\' contribution and benefit base (?:under title II of the Act )?(?:will be|to be|is|will remain|remains) \$([\d,]+) for (\d{4})',tx)
    if m: olb[int(m.group(2))]=int(m.group(1).replace(',',''))
    m=re.search(r'quarter of coverage in (\d{4}) (?:will be|to be|is|will remain) \$([\d,]+)|credited with a quarter of coverage (?:in|for) (\d{4}) (?:will be|to be|is|will remain) \$([\d,]+)|quarter of coverage in (\d{4}) is \$([\d,]+)',tx)
    if m:
        g=[x for x in m.groups() if x]; qc[int(g[0])]=int(g[1].replace(',',''))
# POMS chart maximum-earnings column
ch=json.load(open(ROOT+'/data/poms_factors.json'))
pmax={}
for e,rows in ch.items():
    for (y,mx,avg,fac) in rows: pmax.setdefault(y,set()).add(mx)
for y,s in pmax.items():
    if len(s)>1: out.append(('POMS chart max-earnings inconsistent across charts',y,'POMS',sorted(s),None))
# recompute base, old-law base, QC
NOCOLA={2010,2011,2016}  # years after a December with no COLA (12/2009, 12/2010, 12/2015)
for Y in range(1995,2028):
    prev=base.get(Y-1) or (list(pmax[Y-1])[0] if Y-1 in pmax else None)
    e=prev if Y in NOCOLA else max(prev, rnd(60600*A[Y-2]/A[1992],300))
    if Y in base: chk('OASDI base',Y,'FR',base[Y],e)
    if Y in pmax: chk('OASDI base',Y,'POMS-chart',list(pmax[Y])[0],e)
    po=olb.get(Y-1)
    if po and Y in olb: chk('old-law base',Y,'FR',olb[Y],po if Y in NOCOLA else max(po,rnd(45000*A[Y-2]/A[1992],300)))
    pq=qc.get(Y-1)
    if pq and Y in qc: chk('QC amount',Y,'FR',qc[Y],max(pq,rnd(250*A[Y-2]/A[1976],10)))
print('FR parsed: base',len(base),'old-law',len(olb),'QC',len(qc))
print('checks',nchk,'mismatches',len(out))
for o in out: print('  ',o)
