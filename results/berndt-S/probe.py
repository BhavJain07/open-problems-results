from sympy import primerange
import math
def S_def(k):
    return sum((-1)**(j+1+(h*j)//k) for h in range(1,k) for j in range(1,k))
def S_fast(k):
    tot=0
    for h in range(2,k,2):
        t=0
        for j in range(1,k):
            t+= 1 if ((j+(h*j)%k)%2==0) else -1
        tot-=t
    return tot
for k in range(3,60,2):
    assert S_def(k)==S_fast(k) or not all(k%p for p in range(2,k)), k
for p in primerange(3,400):
    s=S_fast(p); print(p, s, round(s/p,3), round(s/(p*math.log(p)),3), p%8)
