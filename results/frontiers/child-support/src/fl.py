"""Florida s.61.30: schedule checks + time-sharing (11)(b) witnesses.  python3 -I fl.py dl/fl/6130.txt"""
import sys, re, math
from fractions import Fraction as F
rows = {}
for l in open(sys.argv[1]).read().splitlines():
    m = re.match(r'^(\d+)\.00\t(\d+)\t(\d+)\t(\d+)\t(\d+)\t(\d+)\t(\d+)\t?$', l)
    if m:
        g = list(map(int, m.groups())); rows[g[0]] = g[1:]
inc = sorted(rows)
print("rows", len(rows), inc[0], inc[-1], "steps", sorted(set(b-a for a,b in zip(inc,inc[1:]))))
viol_i = [(a,b,k+1,rows[a][k],rows[b][k]) for a,b in zip(inc,inc[1:]) for k in range(6) if rows[b][k] < rows[a][k]]
viol_k = [(a,k+1,rows[a][k],rows[a][k+1]) for a in inc for k in range(5) if rows[a][k+1] < rows[a][k]]
print("income non-monotone:", viol_i); print("children non-monotone:", viol_k)
# flat stretches and phase-in structure at the bottom
for a in inc[:16]: print(a, rows[a], [rows[a][k]-rows[a][0] for k in range(6)])
# increments per $50 for one child near bottom
print("1-child increments:", [rows[b][0]-rows[a][0] for a,b in zip(inc[:20],inc[1:21])])
# implied poverty level if obligation = 0.9*(I - P):  P = I - obl/0.9
print("implied P (one child):", [float(a - F(rows[a][0])/F(9,10)) for a in inc[:8]])
# largest increment per $50 vs 50 (marginal rate on combined income)
mx = max(((rows[b][k]-rows[a][k])/50, a, k+1) for a,b in zip(inc,inc[1:]) for k in range(6))
print("max schedule marginal rate per $50 step:", mx)
# (6)(b) continuity at 10,000
pct = [F(5,100),F(75,1000),F(95,1000),F(11,100),F(12,100),F(125,1000)]
last2 = [(rows[10000][k]-rows[9950][k])/F(50) for k in range(6)]
print("last-step marginal rates vs (6)(b) percentages:", [ (float(a), float(b)) for a,b in zip(last2,pct)])
# ---- time-sharing (11)(b): transfer as function of obligor overnights n (of D days), share s
def transfer(B, s, n, D=365):
    if F(n, D) >= F(20,100):
        t = F(n, D)
        return F(3,2)*B*(s*(1-t) - (1-s)*t)
    return s*B
B = F(rows[5000][0]) # one child, combined 5,000
for s in (F(1),F(9,10),F(3,4),F(3,5),F(1,2)):
    a, b = transfer(B,s,72), transfer(B,s,73)
    print(f"combined 5000, 1 child, B={B}, obligor share {float(s)}: 72 nights {float(a):.2f}, 73 nights {float(b):.2f}, change {float(b-a):+.2f}")
print("leap year: 73/366 >= 20%?", F(73,366) >= F(1,5), " 74/366?", F(74,366) >= F(1,5))
