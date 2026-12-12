import re, glob, json, os, sys
from fractions import Fraction as F
from collections import defaultdict
ROOT=sys.argv[1]
def frtext(f):
    t=open(f,encoding='utf-8',errors='replace').read()
    t=re.sub(r'<[^>]*>','',t); t=re.sub(r'\[\[Page \d+\]\]',' ',t); return re.sub(r'\s+',' ',t)
mentions=defaultdict(set)   # year -> set of (value, source)
# CFR App I
t=open(ROOT+'/dl/law/cfr404C.txt').read().replace('\n',' ')
i=t.find('Appendix I to Subpart C of Part 404—Average of the Total Wages for Years After 1950 Explanation')
seg=t[i:t.find('Appendix II to Subpart C',i)]
for m in re.finditer(r'\|\s*(19\d\d)\s*\|\s*\$?([\d,]+\.\d\d)',seg):
    mentions[int(m.group(1))].add((m.group(2).replace(',',''),'CFR-AppI'))
# FR notices
pat=re.compile(r'(?:national )?average wage index (?:for|of) (?:calendar year )?(\d{4})\s*(?:is|to be|was|of|,|\(|equal to|is determined to be)?\s*\(?\$([\d,]+\.\d\d)')
for f in sorted(glob.glob(ROOT+'/dl/fr/*.txt')):
    if 'list' in f: continue
    tx=frtext(f)
    for m in pat.finditer(tx):
        mentions[int(m.group(1))].add((m.group(2).replace(',',''),'FR:'+os.path.basename(f)[:10]))
# POMS charts
ch=json.load(open(ROOT+'/data/poms_factors.json'))
bad_strings=[]
for e,rows in ch.items():
    for (y,mx,avg,fac) in rows:
        if not re.fullmatch(r'\d{1,3}(,\d{3})*\.\d\d',avg): bad_strings.append((e,y,avg))
        mentions[y].add((avg.replace(',',''),'POMS-chart-'+e))
awi={}
print('== AWI cross-source consistency')
for y in sorted(mentions):
    vals=defaultdict(list)
    for v,s in mentions[y]: vals[v].append(s)
    if len(vals)>1:
        print(y,'CONFLICT',{k:sorted(set(x[:16] for x in v))[:6]+(['...%d'%len(v)] if len(v)>6 else []) for k,v in vals.items()})
    # majority
    awi[y]=max(vals,key=lambda k:len(vals[k]))
print('malformed POMS strings:',bad_strings)
json.dump({y:awi[y] for y in sorted(awi)},open(ROOT+'/data/awi.json','w'),indent=0)
print('years',min(awi),max(awi),len(awi))
# factor check
A={y:F(v) for y,v in awi.items() if re.fullmatch(r'\d+\.\d\d',v)}
def rh(x,d):
    q=F(1,10**d); return F(int(x/q+F(1,2)))*q
def tr(x,d):
    q=F(1,10**d); return F(int(x/q))*q
nf=0; bad=[]; modes=defaultdict(int)
for e,rows in ch.items():
    e=int(e); iy=e-2
    for (y,mx,avg,fac) in rows:
        exact=A[iy]/A[y] if y<=iy else F(1)
        f=F(fac); nf+=1
        r=rh(exact,7)==f; t_=tr(exact,7)==f
        modes[(r,t_)]+=1
        if not r: bad.append((e,y,fac,float(exact)))
print('== POMS indexing factors checked:',nf,' modes (round,trunc):',dict(modes))
for b in bad[:40]: print('  factor mismatch elig',b[0],'year',b[1],'stated',b[2],'exact %.9f'%b[3])
