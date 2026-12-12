"""Pennsylvania Pa.R.Civ.P. 1910.16-2(e), 16-3, 16-4.  python3 -I pa.py dl/pa/s1910.16-3.html"""
import sys, re, math
from fractions import Fraction as F
t = open(sys.argv[1], encoding='utf-8', errors='replace').read()
S = {}
for m in re.finditer(r'<TR><TD>(\d+) </TD>((?:<TD>[\d,]+ ?</TD>){6})</TR>', t):
    S[int(m.group(1))] = [int(x.replace(',','')) for x in re.findall(r'<TD>([\d,]+) ?</TD>', m.group(2))]
inc = sorted(S)
print("schedule rows", len(S), inc[0], inc[-1], "steps", sorted(set(b-a for a,b in zip(inc,inc[1:]))))
print("gaps (missing $50 rows):", [x for x in range(inc[0], inc[-1]+1, 50) if x not in S])
print("income non-monotone:", [(a,b,k+1,S[a][k],S[b][k]) for a,b in zip(inc,inc[1:]) for k in range(6) if S[b][k] < S[a][k]])
print("children non-monotone:", [(a,k+1,S[a][k],S[a][k+1]) for a in inc for k in range(5) if S[a][k+1] < S[a][k]])
mx = sorted(((S[b][k]-S[a][k], a, k+1) for a,b in zip(inc,inc[1:]) for k in range(6)), reverse=True)[:5]
print("largest $50-step increments (amount,row,k):", mx)
# shaded area last rows, read from the rendered official PDF (231 Pa. Code pp. 1910-34..36)
SH = {1:1650, 2:2000, 3:2300, 4:2550, 5:2800, 6:3000}
SSR = 1255
for k in range(1,7):
    last = SH[k]; nxt = last + 50
    lin = [ (r, S[r][k-1], round(F(9,10)*(r-SSR),2)) for r in (1300, last)]
    print(f"k={k}: last shaded {last}: {S[last][k-1]}; first unshaded {nxt}: {S[nxt][k-1]} (+{S[nxt][k-1]-S[last][k-1]}); 0.9*(I-SSR) check {lin}")
# Worked examples (rule text vs printed): share computed exactly vs. rounded to whole percent
def share(a,b): return F(a, a+b)
def wp(x): return F(math.floor(x*100+F(1,2)),100)
ex = [ # (label, obligor, obligee, k, printedB, printed amount, adj pct points)
 ("16-2(b) Ex1 prelim", 2000, 2200, 2, 1445, 694, 0),
 ("16-2(b) Ex1 alt", 2700, 1500, 2, 1445, 925, 0),
 ("16-2(b) Ex2", 2000, 1300, 2, 1156, 705, 0),
 ("16-2(e)(1)(ii) Ex", 1500, 2500, 2, 1377, 523, 0),
 ("16-4(c) Ex1 0%", 5000, 2300, 2, 1960, 1333, 0),
 ("16-4(c) Ex1 40%", 5000, 2300, 2, 1960, 1137, 10),
 ("16-4(c) Ex1 45%", 5000, 2300, 2, 1960, 1039, 15),
 ("16-4(c) Ex1 50%", 5000, 2300, 2, 1960, 941, 20),
 ("16-4(c) Ex2 50%", 3000, 2700, 2, 1715, 909, 0),
 ("16-4(c) Ex3 0%", 3000, 2500, 2, 1694, 932, 0),
 ("16-4(d)(1) Ex1 M", 4000, 2000, 2, 1774, 1189, 0),
 ("16-4(d)(1) Ex1 F", 2000, 4000, 1, 1186, 392, 0),
 ("16-4(d)(1) Ex2 M", 4000, 2000, 1, 1186, 557, 20),
 ("16-4(d)(2) Ex3 F", 2000, 2500, 1, 1011, 344, 10),
 ("16-4(d)(2) Ex3 M", 2500, 2000, 2, 1527, 626, 15),
]
print("== worked examples: schedule lookup / exact-rule amount / rounded-percent amount / printed")
for lab,o,e,k,pb,pa_,adj in ex:
    B = S[o+e][k-1]
    exact = B*(share(o,e) - F(adj,100))
    rp = B*(wp(share(o,e)) - F(adj,100))
    print(f"{lab:22s} B={B}{'' if B==pb else ' (printed '+str(pb)+')'} exact={float(exact):9.2f} roundedpct={float(rp):9.2f} printed={pa_}  diff(exact)={float(exact)-pa_:+.2f}")
# --- 40% cliff and negative share witnesses (rule text, exact)
def obl(o,e,k,n,D=365):
    B = S[o+e][k-1]; s = share(o,e); t = F(n,D)
    if t >= F(40,100): s = s - (t - F(30,100))
    return B*s
o,e = 5000,2300
print("cliff 145->146 nights:", float(obl(o,e,2,145)), float(obl(o,e,2,146)), float(obl(o,e,2,145)-obl(o,e,2,146)))
o,e = 2000,18000
print("negative share: obligor 2000 / obligee 18000, 1 child, 164 nights:", float(obl(o,e,1,164)), " share", float(share(o,e)), " t", 164/365)
print("leap year: 146/366 >= 40%?", F(146,366) >= F(2,5), " but worksheet line 25a divides by 365:", F(146,365))
