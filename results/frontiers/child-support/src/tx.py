"""Texas: exact checks of Fam. Code 154.125/128/129 and the OAG 2026 tax charts + calculator logic.
Usage: python3 -I tx.py <dl/tx/taxcharts2026.txt>"""
import sys, re, math
from fractions import Fraction as F

def r2(x):  # round half up to cents (x Fraction >= 0)
    return F(math.floor(x*100 + F(1,2)), 100)

# ---- 154.125 percentages
P  = {1:F(20,100),2:F(25,100),3:F(30,100),4:F(35,100),5:F(40,100)}
PL = {1:F(15,100),2:F(20,100),3:F(25,100),4:F(30,100),5:F(35,100)}
def p(tab,k): return tab[min(k,5)]   # 6+ : "not less than 5 children"; table 154.129 uses 40/35
CAP = F(11700)
def support(nr, k):
    nr = min(nr, CAP)
    return nr * (p(PL,k) if nr < 1000 else p(P,k))

print("== Notch at $1,000 (154.125(b),(c))")
for k in range(1,6):
    a, b = F(99999,100), F(1000)
    sa, sb = support(a,k), support(b,k)
    left_a, left_b = a - sa, b - sb
    # smallest cent x>=1000 with x - support(x) >= left_a
    rec = math.ceil(left_a / (1-p(P,k)) * 100) / 100
    print(f"k={k}: NR 999.99 -> support {float(sa):.4f} left {float(left_a):.4f};"
          f" NR 1000 -> support {float(sb):.2f} left {float(left_b):.2f};"
          f" drop {float(left_a-left_b):.4f}; recovers at NR {rec:.2f}")

print("== Table 154.129 vs formula 154.128 (and calculator JS rounding)")
T = """0 20.00 25.00 30.00 35.00 40.00 40.00 40.00
1 17.50 22.50 27.38 32.20 37.33 37.71 38.00
2 16.00 20.63 25.20 30.33 35.43 36.00 36.44
3 14.75 19.00 24.00 29.00 34.00 34.67 35.20
4 13.60 18.33 23.14 28.00 32.89 33.60 34.18
5 13.33 17.86 22.50 27.22 32.00 32.73 33.33
6 13.14 17.50 22.00 26.60 31.27 32.00 32.62
7 13.00 17.22 21.60 26.09 30.67 31.38 32.00"""
TL = """0 15.00 20.00 25.00 30.00 35.00 35.00 35.00
1 13.50 18.33 23.13 27.90 32.96 33.25 33.47
2 12.50 17.00 21.50 26.50 31.50 31.94 32.28
3 11.63 15.80 20.63 25.50 30.41 30.92 31.33
4 10.80 15.33 20.00 24.75 29.56 30.10 30.55
5 10.63 15.00 19.53 24.17 28.88 29.43 29.90
6 10.50 14.75 19.17 23.70 28.32 28.88 29.35
7 10.41 14.56 18.88 23.32 27.85 28.40 28.88"""
def parse(s):
    return {int(l.split()[0]): [F(x) for x in l.split()[1:]] for l in s.splitlines()}
def js_pct(tab, n, m):  # emulate csPercent() in IEEE doubles
    tot = n+m
    pt = float(tab[min(tot,5)]); pn = float(tab[min(n,5)])
    credit = (pt/tot)*m
    g = (1-credit)*pn
    return math.floor(g*10000 + 0.5)/10000
for name, tab, TT in (("regular",P,parse(T)),("low-income",PL,parse(TL))):
    bad=[]; jsbad=[]; monoviol=[]
    for m in range(8):
        for n in range(1,8):
            exact = p(tab,n) * (1 - p(tab,n+m)*m/(n+m)) * 100
            printed = TT[m][n-1]
            # half-up rounding to 2 dp
            rr = F(math.floor(exact*100+F(1,2)),100)
            if rr != printed: bad.append((n,m,float(exact),float(printed)))
            js = F(js_pct(tab,n,m)).limit_denominator(100000)*100
            if js != printed: jsbad.append((n,m,float(exact),float(printed),float(js)))
    for m in range(8):
        for n in range(1,7):
            if TT[m][n] < TT[m][n-1]: monoviol.append(('row',m,n))
    for n in range(1,8):
        for m in range(1,8):
            if TT[m][n-1] > TT[m-1][n-1]: monoviol.append(('col',m,n))
    print(name, "table!=round(formula):", bad)
    print(name, "calculator(JS) != table:", jsbad)
    print(name, "monotonicity violations:", monoviol)

# ---- tax chart recomputation (employed persons), 2026 parameters printed in the chart footnotes
SD = F(16100); WB = F(184500)
BR = [(F(0),F(12400),F(10,100)),(F(12400),F(50400),F(12,100)),(F(50400),F(105700),F(22,100)),
      (F(105700),F(201775),F(24,100)),(F(201775),F(256225),F(32,100)),(F(256225),F(640600),F(35,100)),(F(640600),None,F(37,100))]
def fit(ti):
    t=F(0)
    for lo,hi,r in BR:
        if ti>lo: t += (min(ti,hi) if hi else ti)-lo if False else ((min(ti,hi) if hi is not None else ti)-lo)*r
    return t
def employed(mg):
    ag = mg*12
    ss = min(ag,WB)*F(62,1000); med = ag*F(145,10000)
    fi = fit(max(ag-SD,0))
    return r2(ss/12), r2(med/12), r2(fi/12)
def selfemp(mg):
    ag = mg*12; base = ag*F(9235,10000)
    ss = min(base,WB)*F(124,1000); med = base*F(29,1000)
    fi = fit(max(ag - (ss+med)/2 - SD,0))
    return r2(ss/12), r2(med/12), r2(fi/12)
txt = open(sys.argv[1]).read()
sec = txt.split('SELF-EMPLOYED PERSONS')
mism=[]; n=0
for part, fn, nm in ((sec[0],employed,'EMP'),(sec[1],selfemp,'SE')):
    for l in part.splitlines():
        m = re.match(r'\s*\$([\d,]+\.\d\d)\**\s+\$([\d,]+\.\d\d)\s+\$([\d,]+\.\d\d)\s+\$([\d,]+\.\d\d)\s+\$([\d,]+\.\d\d)\s*$', l)
        if not m: continue
        v=[F(x.replace(',','')) for x in m.groups()]
        ss,med,fi = fn(v[0]); n+=1
        net_sum = v[0]-v[1]-v[2]-v[3]
        out=[]
        if (ss,med,fi)!=tuple(v[1:4]): out.append(('cols',float(ss),float(med),float(fi)))
        if net_sum!=v[4]: out.append(('row-sum',float(net_sum)))
        if out: mism.append((nm,[float(x) for x in v],out))
print("== Tax chart rows parsed:", n, " mismatches:", len(mism))
for x in mism: print(x)
