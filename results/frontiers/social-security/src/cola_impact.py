"""Benefit impact of the five COLA years in which the regulation's rounded CPI mean differs from the statute's
exact arithmetical mean (1977, 1985, 1990, 1998, 1999[remedied 7/2001]).
For a worker first eligible in year E with a PIA P (in E), the monthly benefit (unreduced) is followed
month by month to December 2026 under (a) the published COLAs and (b) the statutory COLAs."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from statute import *
def eff_month(y):  # COLA effective month index (year*12+month0)
    return y*12 + (5 if y <= 1982 else 11)
def chain_months(P, E, table, end=2026*12+11):
    """yield (month_index, PIA) from Jan of E to end"""
    p = P; m = E*12
    colas = sorted((eff_month(y), y) for y in table if y >= E)
    k = 0; out = []
    while m <= end:
        while k < len(colas) and colas[k][0] <= m:
            y = colas[k][1]; c = table[y]
            if c:
                x = p * (1 + F(c, 1000)); p = ceil_to(x, DIME) if y <= 1981 else floor_to(x, DIME)
            k += 1
        out.append((m, p)); m += 1
    return out
def mba(p, m):  # 415(g): dollar rounding for benefits after May 1982
    return floor_to(p, DOLLAR) if m >= 1982*12+5 else p
def cohort(E, target2026=F(2000)):
    # find initial PIA (dime) whose published-chain December-2026 PIA is about target2026
    lo, hi = F(1), F(5000)
    for _ in range(40):
        mid = floor_to((lo+hi)/2, DIME)
        if chain_months(mid, E, COLA_PUBLISHED)[-1][1] < target2026: lo = mid + DIME
        else: hi = mid
    P = hi
    a = chain_months(P, E, COLA_PUBLISHED); b = chain_months(P, E, COLA_STATUTE)
    diff = [(m, mba(pb, m) - mba(pa, m)) for (m, pa), (_, pb) in zip(a, b)]
    cum = sum(d for _, d in diff)
    return P, a[-1][1], b[-1][1], mba(a[-1][1], a[-1][0]), mba(b[-1][1], b[-1][0]), cum
print('E   PIA@E   PIA Dec2026 pub/stat   MBA Dec2026 pub/stat   cumulative (stat - pub) through Dec 2026')
rows=[]
for E in (1976, 1979, 1982, 1984, 1986, 1989, 1991, 1995, 1998, 1999):
    P, pa, pb, ma, mb, cum = cohort(E)
    rows.append((E, P, pa, pb, ma, mb, cum))
    print(E, float(P), float(pa), float(pb), int(ma), int(mb), float(cum))
# distribution over PIA levels for the 1991-1998 cohorts (only the 1998 flip applies)
import statistics
for E in (1991, 1998):
    ds=[]
    for P10 in range(3000, 30001, 7):
        P=F(P10,10)
        a=chain_months(P,E,COLA_PUBLISHED)[-1]; b=chain_months(P,E,COLA_STATUTE)[-1]
        ds.append(int(mba(b[1],b[0])-mba(a[1],a[0])))
    print('E=%d: Dec-2026 monthly diff over PIA@E in [$300,$3000]: mean %.3f, share>0 %.3f, min %d max %d' % (E, statistics.mean(ds), sum(1 for d in ds if d>0)/len(ds), min(ds), max(ds)))
