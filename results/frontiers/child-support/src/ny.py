"""New York CSSA (FCA 413(1)(c),(d); DRL 240(1-b)) vs the OTDA Child Support Standards Chart (LDSS-4515, 03/01/2026).
Usage: python3 -I ny.py <dl/ny/CSSA.txt>"""
import sys, re, math
from fractions import Fraction as F
POV, SSR, CAP = F(15960), F(21546), F(193000)
PCT = [None, F(17,100), F(25,100), F(29,100), F(31,100), F(35,100)]
def basic(I, k, apply_above_cap=True):
    """Obligor-only case (combined income = obligor income I). Annual."""
    base = I if apply_above_cap else min(I, CAP)
    B = PCT[k]*base
    if I - B < POV: return F(300)
    if I - B < SSR: return max(F(600), I - SSR)
    return B
def rnd(x): return math.floor(x + F(1,2))   # nearest dollar, half up
txt = open(sys.argv[1]).read()
rows = {}
for l in txt.splitlines():
    for m in re.finditer(r'(\d{1,3}(?:,\d{3})*|000)\s+(\d{1,3}(?:,\d{3})*)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)', l):
        g = [int(x.replace(',','')) for x in m.groups()]
        rows[g[0]] = g[2:]
print("chart rows:", len(rows), "min", min(rows), "max", max(rows))
mism = []
for lo, vals in sorted(rows.items()):
    for k in range(1,6):
        c = rnd(basic(F(lo), k))
        if c != vals[k-1]: mism.append((lo, k, vals[k-1], c))
print("cells:", 5*len(rows), "mismatches vs statute (lower-bound reading):", len(mism))
for x in mism[:40]: print("  ", x)
# non-monotonicity in number of children within the chart
nm = [(lo,k) for lo,v in sorted(rows.items()) for k in range(1,5) if v[k] < v[k-1]]
print("chart rows where more children => smaller obligation:", len(nm))
worst = max(((v[k-1]-v[k], lo, k) for lo,v in rows.items() for k in range(1,5)), default=None)
print("largest chart drop (k -> k+1):", worst)
# income non-monotonicity in the chart (obligor keeps less at a higher row)
inm = []
prev = None
for lo, v in sorted(rows.items()):
    if prev:
        for k in range(1,6):
            if lo - v[k-1] < prev[0] - prev[1][k-1]: inm.append((prev[0], lo, k, prev[0]-prev[1][k-1], lo-v[k-1]))
    prev = (lo, v)
print("adjacent chart rows where obligor keeps less after a $100 raise:", len(inm))
for x in inm: print("  ", x)
# exact statutory witnesses (cent resolution)
print("== exact witnesses (statute, cent incomes)")
for k in range(1,6):
    thr = POV/(1-PCT[k])                 # I - p I >= POV  <=> I >= thr
    a = F(math.ceil(thr*100)-1,100); b = F(math.ceil(thr*100),100)
    if b - PCT[k]*b < POV: a, b = b, b+F(1,100)
    ka, kb = a - basic(a,k), b - basic(b,k)
    # income at which the obligor first keeps as much as at a
    x = b
    # solve piecewise: keep(I) = I - basic(I)
    lo_, hi_ = b, F(200000)
    # find smallest cent I >= b with keep(I) >= ka (keep is nondecreasing on [b, inf))
    while hi_ - lo_ > F(1,100):
        mid = F(math.floor((lo_+hi_)/2*100),100)
        if mid - basic(mid,k) >= ka: hi_ = mid
        else: lo_ = mid + F(1,100) if mid==lo_ else mid
    rec = hi_ if hi_ - basic(hi_,k) >= ka else lo_
    print(f"k={k}: I={float(a):.2f} obligation {float(basic(a,k)):.2f} keeps {float(ka):.2f}; "
          f"I={float(b):.2f} obligation {float(basic(b,k)):.2f} keeps {float(kb):.2f}; drop {float(ka-kb):.2f}; keeps as much again at I={float(rec):.2f}")
I = F(2455384,100)
print("Same income I=24553.84, obligations by k:", [float(basic(I,k)) for k in range(1,6)])
