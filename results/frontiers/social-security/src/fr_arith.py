"""Generic arithmetic checker for SSA Federal Register COLA/wage-index notices.
For every sentence stating a product/ratio result, test whether the stated result equals
an exact rational recomputation (x*y/z or x*y) of amounts stated earlier in the same
or previous sentence, rounded to the cent (half-up) or truncated. Flags near-misses."""
import re, sys, glob, os
from fractions import Fraction as F
AMT = re.compile(r'\$?\d{1,3}(?:,\d{3})*(?:\.\d+)?|\$?\d+(?:\.\d+)?')
def amts(s):
    out=[]
    for m in re.finditer(r'(\$)?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\d+)', s):
        txt=m.group(2).replace(',','')
        v=F(txt)
        dec=len(txt.split('.')[1]) if '.' in txt else 0
        out.append((v,dec,m.group(1) is not None,m.start()))
    return out
def rnd(v,dec):  # half-up to dec places
    q=F(1,10**dec); return F(int((v/q)+F(1,2)),1)*q if v>=0 else -rnd(-v,dec)
def trunc(v,dec):
    q=F(1,10**dec); return F(int(v/q),1)*q
def text(f):
    t=open(f,encoding='utf-8',errors='replace').read()
    t=re.sub(r'<[^>]*>','',t); t=re.sub(r'\[\[Page \d+\]\]',' ',t)
    t=re.sub(r'\s+',' ',t)
    return t
def sentences(t):
    return re.split(r'(?<=[a-z0-9\)%])\. (?=[A-Z(])', t)
results=[]
for f in sorted(glob.glob(sys.argv[1]+'/*.txt')):
    if 'list' in f: continue
    t=text(f); ss=sentences(t)
    for i,s in enumerate(ss):
        if not re.search(r'produces|which equals|equals \$|is \$[\d,]+\.\d\d\b.*times|results in|yields', s): continue
        ctx=(ss[i-1]+' ' if i>0 else '')+s
        A=[a for a in amts(ctx) if not (a[1]==0 and 1900<=a[0]<=2100)]  # drop years
        if len(A)<3: continue
        # targets: amounts in s after keyword
        k=re.search(r'produces|which equals|equals|results in|yields',s).start()
        off=len(ctx)-len(s)
        targets=[a for a in A if a[3]>=off+k and a[1]>=2]
        inputs=[a for a in A if a[3]<off+k]
        for (p,pd,_,_) in targets:
            best=None
            for x in inputs:
                for y in inputs:
                    if y is x: continue
                    for z in inputs+[None]:
                        if z is x or z is y: continue
                        if z is None: v=x[0]*y[0]
                        else:
                            if z[0]==0: continue
                            v=x[0]*y[0]/z[0]
                        if v==0: continue
                        rel=abs(v-p)/p
                        if rel<F(1,200):
                            cand=(rel,v,x[0],y[0],None if z is None else z[0])
                            if best is None or cand[0]<best[0]: best=cand
            if best:
                rel,v,x,y,z=best
                ok_r = rnd(v,pd)==p; ok_t = trunc(v,pd)==p
                results.append((os.path.basename(f),float(x),float(y),None if z is None else float(z),float(p),pd,float(v),ok_r,ok_t,s[:300]))
bad=[r for r in results if not r[7]]
print('checked statements:',len(results),' round-half-up mismatches:',len(bad))
for r in results:
    flag = 'OK ' if r[7] else ('TRUNC' if r[8] else 'BAD')
    print(flag, r[0], f'{r[1]:.7g} * {r[2]:.7g} / {r[3]} = {r[6]:.6f} stated {r[4]:.{r[5]}f}')
    if flag!='OK ': print('     ',r[9])
