"""California Fam. Code 4055 (operative 2024-09-01): K bands, gaps, non-monotonicity, LIA marginal rates.  python3 -I ca.py"""
from fractions import Fraction as F
import math
def frac(TN):
    if 0 <= TN <= 2900: return F(165,1000) + TN/82857
    if 2901 <= TN <= 5000: return F(131,1000) + TN/42149
    if 5001 <= TN <= 10000: return F(250,1000)
    if 10001 <= TN <= 15000: return F(10,100) + F(1499)/TN
    if TN > 15000: return F(12,100) + F(1200)/TN
    return None                     # gap: (2900,2901), (5000,5001), (10000,10001)
MULT = {1:F(1),2:F(16,10),3:F(2),4:F(23,10),5:F(25,10),6:F(2625,1000),7:F(275,100),8:F(2813,1000),9:F(2844,1000),10:F(286,100)}
def cs(HN, LN, Hp, k=1):
    TN = HN + LN
    f = frac(TN)
    if f is None: return None
    K = (1+Hp if Hp <= F(1,2) else 2-Hp) * f
    return K * (HN - Hp*TN) * MULT[k]
print("gaps: TN=2900.50 ->", frac(F(580100,200)), "; 5000.50 ->", frac(F(1000100,200)), "; 10000.50 ->", frac(F(2000100,200)))
for a, b in ((2900, 2901), (5000, 5001), (10000, 10001), (15000, F(1500001,100))):
    print(f"sole earner H%=0 k=1: TN {a} -> CS {float(cs(F(a),0,0)):.4f};  TN {float(b)} -> CS {float(cs(F(b),0,0)):.4f}")
for k in (1, 10):
    for Hp in (F(0), F(1,2)):
        for a, b in ((2900, 2901), (10000, 10001)):
            # obligor high earner, other parent zero income
            d = cs(F(b),0,Hp,k) - cs(F(a),0,Hp,k)
            print(f"  k={k} H%={float(Hp)}: CS({b}) - CS({a}) = {float(d):+.4f}")
# where would the two lower bands have met?
x = (F(165,1000) - F(131,1000)) / (F(1,42149) - F(1,82857))
print("bands 1/2 fractions equal at TN =", float(x), "; fraction at 2900 (band1) =", float(frac(F(2900))), " at 2901 (band2) =", float(frac(F(2901))))
# smallest TN >= 2901 (integer) where CS(band2) >= CS(2900)
t = 2901
while cs(F(t),0,0) < cs(F(2900),0,0): t += 1
print("sole earner, H%=0: CS first regains CS(2900) at TN =", t)
# Low-income adjustment (b)(7): presumptive lowest amount = CS * N / M, M = full-time minimum wage gross
M = F(1690,100)*40*52/12
print("M (2026, $16.90/h) =", float(M))
def lia_cs(N, k, Hp=F(0)):
    c = cs(N, F(0), Hp, k)
    return c * N / M if N < M else c
for k in (3, 4, 5, 10):
    a, b = F(2901), F(2929)
    ka, kb = a - lia_cs(a,k), b - lia_cs(b,k)
    print(f"LIA k={k}: N=2901 support {float(lia_cs(a,k)):.2f} keeps {float(ka):.2f};  N=2929 support {float(lia_cs(b,k)):.2f} keeps {float(kb):.2f}; change {float(kb-ka):+.2f}")
# exact >100% band: integer N in [2901, M) where keep(N+1) < keep(N), for k=4
for k in (4, 10):
    band = [N for N in range(2901, 2929) if (N+1 - lia_cs(F(N+1),k)) < (N - lia_cs(F(N),k))]
    band1 = [N for N in range(1, 2900) if (N+1 - lia_cs(F(N+1),k)) < (N - lia_cs(F(N),k))]
    print(f"k={k}: integer N where +$1 net lowers obligor's remaining income: band2 {band[:1]}..{band[-1:]} ({len(band)}), band1 {band1[:1]}..{band1[-1:]} ({len(band1)})")
