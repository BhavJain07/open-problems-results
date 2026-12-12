import json, glob, sys
from fractions import Fraction as F
D=sys.argv[1]
cpi={'SA0':{}, 'AA0':{}}
for f in glob.glob(D+'/cpiw_*.json'):
    for s in json.load(open(f))['Results']['series']:
        k=s['seriesID'][-3:]
        for r in s['data']:
            if r['period'].startswith('M') and r['period']!='M13': cpi[k][(int(r['year']),int(r['period'][1:]))]=r['value']
def rh(x,d=1):
    q=F(1,10**d); return F(int(x/q+F(1,2)))*q
def qmean(base,y,q,exact):
    v=[F(cpi[base][(y,m)]) for m in range(3*q-2,3*q+1)]
    s=sum(v)/3
    return s if exact else rh(s,1)
# (label, from (y,q), to (y,q), announced tenths)
steps=[('JUN-1975',(1974,2),(1975,1),80),('JUN-1976',(1975,1),(1976,1),64),('JUN-1977',(1976,1),(1977,1),59),
('JUN-1978',(1977,1),(1978,1),65),('JUN-1979',(1978,1),(1979,1),99),('JUN-1980',(1979,1),(1980,1),143),('JUN-1981',(1980,1),(1981,1),112),
('JUN-1982',(1981,1),(1982,1),74),('DEC-1983',(1982,1),(1983,3),35),('DEC-1984',(1983,3),(1984,3),35),('DEC-1985',(1984,3),(1985,3),31),
('DEC-1986',(1985,3),(1986,3),13),('DEC-1987',(1986,3),(1987,3),42),('DEC-1988',(1987,3),(1988,3),40),('DEC-1989',(1988,3),(1989,3),47),
('DEC-1990',(1989,3),(1990,3),54),('DEC-1991',(1990,3),(1991,3),37),('DEC-1992',(1991,3),(1992,3),30),('DEC-1993',(1992,3),(1993,3),26),
('DEC-1994',(1993,3),(1994,3),28),('DEC-1995',(1994,3),(1995,3),26),('DEC-1996',(1995,3),(1996,3),29),('DEC-1997',(1996,3),(1997,3),21),
('DEC-1998',(1997,3),(1998,3),13),('DEC-1999',(1998,3),(1999,3),24),('DEC-2000',(1999,3),(2000,3),35),('DEC-2001',(2000,3),(2001,3),26)]
print('label  ann | 1967base: reg stat exact% | 1982-84base: reg stat exact%')
for lab,a,b,ann in steps:
    row=[lab,ann/10]
    for base in ('AA0','SA0'):
        r=[]
        for exact in (False,True):
            p=(qmean(base,*b,exact)/qmean(base,*a,exact)-1)*100
            r.append(p)
        row+= [float(rh(r[0])), float(rh(r[1])), round(float(r[1]),4)]
    flag=[]
    if row[2]!=row[3]: flag.append('1967:reg!=stat')
    if row[5]!=row[6]: flag.append('8284:reg!=stat')
    print(*row, *flag)
