import re, glob, sys
from fractions import Fraction as F
ROOT=sys.argv[1]
def frtext(f):
    t=open(f,encoding='utf-8',errors='replace').read()
    t=re.sub(r'<[^>]*>','',t); t=re.sub(r'\[\[Page \d+\]\]',' ',t); return re.sub(r'\s+',' ',t)
def rh(x): return F(int(x*100+F(1,2)),100)
num=lambda s:F(s.replace(',',''))
rows={}; issues=[]; n=0
for f in sorted(glob.glob(ROOT+'/dl/fr/*.txt')):
    if 'list' in f or 'rule' in f: continue
    t=frtext(f)
    y=re.search(r'Determinations for (?:the Year )?(\d{4})|(\d{4}) Cost-of-Living',t); Y=int(y.group(1) or y.group(2))
    m=re.search(r'unrounded[^$]{0,80}\$([\d,]+\.\d\d), \$([\d,]+\.\d\d),? and \$([\d,]+\.\d\d)[^$]{0,200}?([\d.]+) percent to \$([\d,]+\.\d\d), \$([\d,]+\.\d\d),? and \$([\d,]+\.\d\d)',t)
    m2=re.search(r'annual amounts, effective for \d{4}, are \$([\d,]+), \$([\d,]+),? and \$([\d,]+)',t)
    m3=re.search(r'monthly amounts for \d{4}\s*-*\s*\$([\d,]+), \$([\d,]+),? and \$([\d,]+)',t)
    if not m: continue
    old=[num(m.group(i)) for i in (1,2,3)]; pct=F(m.group(4)); new=[num(m.group(i)) for i in (5,6,7)]
    rows[Y]=(old,new,pct,f[-30:])
    for o,nw in zip(old,new):
        n+=1
        if rh(o*(1+pct/100))!=nw: issues.append(('unrounded step',Y,str(o),str(pct),str(nw),str(rh(o*(1+pct/100)))))
    if m2:
        ann=[num(m2.group(i)) for i in (1,2,3)]
        for nw,a in zip(new,ann):
            n+=1
            if F(int(nw/12))*12!=a: issues.append(('floor to $12',Y,str(nw),str(a)))
        if m3:
            for a,mo in zip(ann,[num(m3.group(i)) for i in (1,2,3)]):
                n+=1
                if a/12!=mo: issues.append(('monthly',Y,str(a),str(mo)))
for Y in sorted(rows):
    if Y-1 in rows:
        for a,b in zip(rows[Y-1][1],rows[Y][0]):
            n+=1
            if a!=b: issues.append(('carry-over',Y,str(a),str(b)))
print('SSI chain years',sorted(rows),'checks',n,'issues',len(issues))
for i in issues: print('  ',i)
