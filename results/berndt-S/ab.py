from fractions import Fraction as F
from math import gcd
def saw(x):  # ((x)) for Fraction
    if x.denominator==1: return F(0)
    return x - (x.numerator//x.denominator) - F(1,2)
def s(h,k):
    return sum(saw(F(r,k))*saw(F(h*r,k)) for r in range(1,k))
fast={}
for line in open('fast3000.txt'):
    a,b=map(int,line.split()); fast[a]=b
for k in [3,5,7,11,13,17,19,23,29,31,37,41,43]:
    al=sum(s(j,k) for j in range(1,k-1,2))
    be=sum(s(j,2*k) for j in range(1,k-1,2))
    print(k, fast[k], 8*be-4*al, al, be)
