# power series criterion up to ≃ (Bell-Goh / Ochem style, as in Domenech-Ochem Sec. 8):
# p is 3-avoidable if 1-3x+prod_X T_{k_X}(x) has a positive real root, where
# T_k(x)=sum_l [(3^l-P_l)2^(k-1)+P_l] x^(k l), P_l = 3^ceil(l/2) (palindromes of length l).
from fractions import Fraction
import sys
KMAX=14
G=[i/4000*0.5773 for i in range(1,4000)]
def T(k,x):
    y=x**k
    A=3*y/(1-3*y); B=(3*y+3*y*y)/(1-3*y*y)
    return 2**(k-1)*A-(2**(k-1)-1)*B
tab={k:[T(k,x) for x in G] for k in range(2,KMAX+1)}
def ok(prof):
    for gi,x in enumerate(G):
        p=1.0
        for k in prof: p*=tab[k][gi]
        if 1-3*x+p<=0: return True
    return False
for v in range(1,12):
    fails=[]
    def rec(prefix,start):
        if len(prefix)==v:
            if not ok(prefix): fails.append(tuple(prefix))
            return True
        any_fail=False
        for k in range(start,KMAX+1):
            before=len(fails); rec(prefix+[k],k)
            if len(fails)==before: break   # monotone: larger k only helps
        return
    rec([],2)
    print(v,len(fails),"maxlen",max([sum(f) for f in fails],default=0),fails[:12])
    sys.stdout.flush()
