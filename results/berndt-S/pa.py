from fractions import Fraction as F
import math
def s(h,k):
    h%=k
    # fast exact via reciprocity
    sign=1; acc=F(0)
    a,b=h,k
    while a!=0 and b!=1:
        a%=b
        if a==0: break
        # s(a,b) = -s(b,a) + (a/b+b/a+1/(ab))/12 - 1/4
        acc+= sign*(F(a,b)+F(b,a)+F(1,a*b))/12 - sign*F(1,4)
        sign=-sign; a,b=b,a
    return acc
fast={}
for line in open('fast3000.txt'):
    a,b=map(int,line.split()); fast[a]=b
for k in [3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83]:
    P=lambda a: sum(s(a*m,k) for m in range(1,(k+1)//2))
    P1,P2,P4=P(1),P(2),P(4)
    print(k, fast[k], 8*P1-20*P2+8*P4, float(P1),float(P2),float(P4), P1*k*12, P2*k*12, P4*12*k)
