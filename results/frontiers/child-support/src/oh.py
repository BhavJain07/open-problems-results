"""Ohio R.C. 3119.021(B)(1) piecewise-linear basic obligation: continuity / monotonicity in exact arithmetic;
R.C. 3119.051 90-overnight reduction.  python3 -I oh.py dl/oh/3119.021.txt"""
import sys, re
from fractions import Fraction as F
t = open(sys.argv[1]).read()
parts = re.split(r'\(([a-f])\) For (?:one child|two children|three children|four children|five children|six children):', t)
tabs = {}
for i in range(1, len(parts), 2):
    k = 'abcdef'.index(parts[i]) + 1
    body = parts[i+1].split('\n (')[0] if k == 6 else parts[i+1]
    rows = []
    m0 = re.search(r'\$11,510\.40 or less\t([\d.]+)% of the amount of income', body)
    rows.append((F(0), F('11510.40'), F(0), F(m0.group(1))/100, None))
    for m in re.finditer(r'More than \$([\d,.]+),? but not more than \$([\d,.]+)\tIncome of \$([\d,.]+) multiplied by ([\d.]+)% plus ([\d.]+)% of the amount ?of ?income in excess of \$([\d,.]+)', body):
        lo, hi, base, p, q, ex = [F(x.replace(',','')) for x in m.groups()]
        assert base == lo == ex, (k, m.groups())
        rows.append((lo, hi, base*p/100, q/100, lo))
    tabs[k] = rows
def f(k, x):
    for lo, hi, a, r, ex in tabs[k]:
        if (lo < x or (lo == 0 and x >= 0)) and x <= hi:
            return a + r*(x - (ex if ex is not None else 0)) if ex is not None else r*x
    return None
print({k: len(v) for k, v in tabs.items()})
jumps = []
for k, rows in tabs.items():
    for (lo1, hi1, *_), (lo2, hi2, *_ ) in zip(rows, rows[1:]):
        assert hi1 == lo2, ("bracket gap/overlap", k, hi1, lo2)
        left = f(k, hi1); right_limit = tabs[k][[r[0] for r in rows].index(lo2)][2]
        jumps.append((k, float(hi1), float(right_limit - left)))
neg = [j for j in jumps if j[2] < 0]
print("bracket boundaries:", len(jumps), " downward jumps (formula decreases as income crosses the boundary):", len(neg))
for j in sorted(neg, key=lambda j: j[2])[:8]: print("   k=%d at $%.2f: jump %+.4f" % j)
print("largest |jump|:", max(jumps, key=lambda j: abs(j[2])))
# children monotonicity at all breakpoints (piecewise linear => suffices to check breakpoints and right-limits)
pts = sorted({r[1] for r in tabs[1]} | {r[0] for r in tabs[1]})
bad = [(k, float(x)) for x in pts for k in range(1,6) if f(k+1, x) is not None and f(k, x) is not None and f(k+1, x) < f(k, x)]
print("children non-monotone at breakpoints:", bad)
# exact witness of a downward jump
k, x, d = sorted(neg, key=lambda j: j[2])[0]
X = F(str(x))
print(f"witness k={k}: f({X}) = {float(f(k,X)):.6f}, f({X}+0.01) = {float(f(k,X+F(1,100))):.6f}")
# 90-overnight cliff (annual individual obligation A): 89 -> A, 90 -> 0.9A
A = F(10000)
print("R.C. 3119.051: annual obligation 10,000: 89 overnights ->", A, "; 90 overnights ->", A*F(9,10))
