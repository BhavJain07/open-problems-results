"""Emit the CPI-W quarterly sums (in units of 0.001 index point) used for every COLA 1975-2026, for Lean."""
import json, glob, re, sys, os
from fractions import Fraction as F
ROOT=sys.argv[1]
cpi={'SA0':{}, 'AA0':{}}
for f in glob.glob(ROOT+'/dl/bls/cpiw_*.json'):
    for s in json.load(open(f))['Results']['series']:
        for r in s['data']:
            if r['period']!='M13': cpi[s['seriesID'][-3:]][(int(r['year']),int(r['period'][1:]))]=r['value']
# FR-quoted values (1995-2026) override/extend
def frtext(f):
    t=open(f,encoding='utf-8',errors='replace').read()
    t=re.sub(r'<[^>]*>','',t); t=re.sub(r'\[\[Page \d+\]\]',' ',t); return re.sub(r'\s+',' ',t)
MN={'July':7,'August':8,'September':9}
for f in sorted(glob.glob(ROOT+'/dl/fr/*.txt')):
    if 'list' in f or 'rule' in f: continue
    for m in re.finditer(r'(July|August|September) (\d{4}),? (\d{2,3}\.\d{1,3})(?!\d)',frtext(f)):
        cpi['SA0'][(int(m.group(2)),MN[m.group(1)])]=m.group(3)
def qsum(base,y,q):
    vals=[cpi[base][(y,m)] for m in range(3*q-2,3*q+1)]
    dec=max(len(v.split('.')[1]) for v in vals)
    return sum(int(F(v)*1000) for v in vals), dec
pub={1975:80,1976:64,1977:59,1978:65,1979:99,1980:143,1981:112,1982:74,1983:35,1984:35,1985:31,1986:13,1987:42,1988:40,1989:47,1990:54,1991:37,1992:30,1993:26,1994:28,1995:26,1996:29,1997:21,1998:13,1999:24,2000:35,2001:26,2002:14,2003:21,2004:27,2005:41,2006:33,2007:23,2008:58,2009:0,2010:0,2011:36,2012:17,2013:15,2014:17,2015:0,2016:3,2017:20,2018:28,2019:16,2020:13,2021:59,2022:87,2023:32,2024:25,2025:28,2026:36}
rows=[]
lastcq=None
for Y in range(1975,2027):
    if Y<=1982: a=(1974,2) if Y==1975 else (Y-1,1); b=(Y,1); base='AA0'
    elif Y==1983: a=(1982,1); b=(1983,1); base='AA0'
    else:
        a=(lastcq,3) if lastcq else (Y-1,3); b=(Y,3); base='AA0' if Y<=1987 else 'SA0'
    s0,d0=qsum(base,*a); s1,d1=qsum(base,*b)
    unit=10**(3-d1)   # regulation rounds both means to the ending quarter's decimals
    rows.append((Y,base,a,b,s0,s1,unit,pub[Y]))
    if Y>=1983 and pub[Y]>0: lastcq=Y
print('def colaData : List (Nat × Nat × Nat × Nat × Nat) := [')
print(',\n'.join(f'  ({Y}, {s0}, {s1}, {unit}, {p})' for (Y,base,a,b,s0,s1,unit,p) in rows))
print(']')
json.dump(rows,open(ROOT+'/data/cola_inputs.json','w'))
