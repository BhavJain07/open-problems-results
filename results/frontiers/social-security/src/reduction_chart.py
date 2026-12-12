import re, sys
from fractions import Fraction as F
t=open(sys.argv[1]).read()
toks=[x.strip().replace('​','') for x in t.split('|')]
toks=[x for x in toks if x]
def rh(x,d=1):
    q=F(1,10**d); return F(int(x/q+F(1,2)))*q
def red(m):  # retirement: 5/9% first 36, 5/12% beyond
    return F(5,9)*min(m,36)+F(5,12)*max(m-36,0)
fras=None; out=[]; n=0; i=0
while i<len(toks):
    tk=toks[i]
    if tk.startswith('FRA ='):
        fras=[]; j=i+1
        while j<len(toks) and re.fullmatch(r'\d\d(\+\d+)?',toks[j]):
            a=toks[j].split('+'); fras.append(int(a[0])*12+(int(a[1]) if len(a)>1 else 0)); j+=1
        i=j; continue
    m=re.fullmatch(r'(?:Age )?(\d\d)(?:\+(\d+))?',tk)
    if fras and m and int(m.group(1))>=62 and int(m.group(1))<=70:
        age=int(m.group(1))*12+int(m.group(2) or 0)
        vals=toks[i+1:i+1+len(fras)]
        if all(re.fullmatch(r'\d+(\.\d+)?',v) for v in vals):
            for fra,v in zip(fras,vals):
                mm=fra-age
                exp=rh(100-red(mm)) if mm>0 else F(100)
                n+=1
                if F(v)!=exp: out.append((tk,'FRA=%d+%d'%(fra//12,fra%12),v,float(exp),float(100-red(mm)) if mm>0 else 100))
            i+=1+len(fras); continue
    i+=1
print('reduction-chart cells checked',n,'mismatches',len(out))
for o in out: print('  ',o)
