import json, re, glob, sys
from fractions import Fraction as F
ROOT=sys.argv[1]
T=json.load(open(ROOT+'/data/specmin_poms.json'))
def num(s): 
    s=s.replace(',','').replace('*','').strip()
    return F(s) if re.fullmatch(r'\d+(\.\d+)?',s) else None
def fl(x): return F(int(x*10),10)       # floor to dime (x>=0)
def ce(x): 
    q=x*10; return F(int(q) + (0 if q==int(q) else 1),10)
# COLA history (POMS RS 00601.120 list), percent in tenths
cola={'JUN-1979':99,'JUN-1980':143,'JUN-1981':112,'JUN-1982':74,'DEC-1983':35,'DEC-1984':35,'DEC-1985':31,'DEC-1986':13,
'DEC-1987':42,'DEC-1988':40,'DEC-1989':47,'DEC-1990':54,'DEC-1991':37,'DEC-1992':30,'DEC-1993':26,'DEC-1994':28,'DEC-1995':26,
'DEC-1996':29,'DEC-1997':21,'DEC-1998':13,'DEC-1999':24,'DEC-2000':35,'DEC-2001':26,'DEC-2002':14,'DEC-2003':21,'DEC-2004':27,
'DEC-2005':41,'DEC-2006':33,'DEC-2007':23,'DEC-2008':58,'DEC-2009':0,'DEC-2010':0,'DEC-2011':36,'DEC-2012':17,'DEC-2013':15,'DEC-2014':17,
'DEC-2015':0,'DEC-2016':3,'DEC-2017':20,'DEC-2018':28,'DEC-2019':16,'DEC-2020':13,'DEC-2021':59,'DEC-2022':87,'DEC-2023':32,
'DEC-2024':25,'DEC-2025':28,'DEC-2026':36}
order=list(cola)
def step(v,lab):
    r=1+F(cola[lab],1000)
    return ce(v*r) if lab<'JUN-1982' and lab.startswith('JUN-19') and int(lab[-4:])<1982 else fl(v*r)
def chain_check(get, name):
    """get(label,kind,n)->Fraction or None"""
    issues=[]; checked=0
    for kind in ('PIA','MAX'):
        for n in range(11,31):
            prev=None; prevlab=None
            for lab in order+['JUL-2001']:
                pass
            seq=[l for l in order]
            # Build chain: JAN-1979 base for PIA
            v = F(23,2)*(n-10) if kind=='PIA' else None
            for lab in seq:
                stated=get(lab,kind,n)
                if lab=='DEC-2001':  # July 2001 correction precedes
                    jul=get('JUL-2001',kind,n)
                    if v is not None and base98 is not None:
                        exp_jul=fl(fl(base98*F(1025,1000))*F(1035,1000))
                        checked+=1
                        if jul is not None and jul!=exp_jul: issues.append((name,kind,n,'JUL-2001',str(exp_jul),str(jul)))
                        v=jul if jul is not None else exp_jul
                if lab=='DEC-1998': base98=None
                if v is not None:
                    exp=step(v,lab)
                    if stated is not None:
                        checked+=1
                        if stated!=exp: issues.append((name,kind,n,lab,str(exp),str(stated)))
                if lab=='DEC-1998': base98 = stated if stated is not None else (exp if v is not None else None)
                v = stated if stated is not None else (exp if v is not None else None)
    return checked, issues
def poms_get(lab,kind,n):
    d=T.get(f'{lab}-{kind}'); 
    if d is None: return None
    s=d.get(str(n)); return num(s) if s else None
c,iss=chain_check(poms_get,'POMS RS00640.075')
print('POMS special-minimum chain: checked',c,'mismatches',len(iss))
for i in iss: print('  ',i)
# FR tables
fr={}
for f in sorted(glob.glob(ROOT+'/dl/fr/*.txt')):
    t=open(f,encoding='utf-8',errors='replace').read()
    m=re.search(r'Special Minimum[^\n]*\n(?:.*\n){0,12}?.*Payable for\s*\n?\s*(December|June|July)\s+(\d{4})',t)
    if not m: 
        m=re.search(r'(December|June) (\d{4})\s*\n\s*-{20,}',t)
    rows=re.findall(r'\n\s*(1[1-9]|2\d|30)\.{3,}\s*\$?([\d,]+\.\d\d)\s+\$?([\d,]+\.\d\d)',t)
    if len(rows)>=20 and m:
        lab=('DEC' if m.group(1)=='December' else m.group(1)[:3].upper())+'-'+m.group(2)
        fr.setdefault(lab,{})
        for n,p,x in rows[:20]: fr[lab][int(n)]=(F(p.replace(',','')),F(x.replace(',','')),f.split('/')[-1][:10])
print('FR special-minimum tables found:',sorted(fr))
def fr_get(lab,kind,n):
    d=fr.get(lab); 
    if not d or n not in d: return None
    return d[n][0] if kind=='PIA' else d[n][1]
# FR vs POMS direct comparison
dd=[]
for lab in fr:
    for n in fr[lab]:
        for k,idx in (('PIA',0),('MAX',1)):
            p=poms_get(lab,k,n)
            if p is not None and p!=fr[lab][n][idx]: dd.append((lab,k,n,'FR',str(fr[lab][n][idx]),'POMS',str(p)))
print('FR vs POMS cell disagreements:',len(dd))
for x in dd: print('  ',x)
# FR chain: check each FR table against previous POMS/FR value * COLA
iss2=[]; c2=0
for lab in sorted(fr, key=lambda l:order.index(l) if l in order else 999):
    i=order.index(lab); prev=order[i-1]
    for n in range(11,31):
        for k,idx in (('PIA',0),('MAX',1)):
            pv=fr_get(prev,k,n) or poms_get(prev,k,n)
            if prev=='DEC-2000' and lab=='DEC-2001': pv=poms_get('JUL-2001',k,n)
            if pv is None: continue
            exp=step(pv,lab); c2+=1
            if exp!=fr[lab][n][idx]: iss2.append((lab,k,n,'expected',str(exp),'FR',str(fr[lab][n][idx])))
print('FR one-step chain checks:',c2,'mismatches',len(iss2))
for x in iss2: print('  ',x)
