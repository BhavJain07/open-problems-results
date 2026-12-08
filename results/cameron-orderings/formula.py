"""Count rule-parameter sets (mod scaling by F_q^*) by brute force over
ordered set partitions and compare with the closed form."""
from math import factorial as f
from functools import lru_cache
def opart_sum(m, w):
    # sum over ordered set partitions of an m-set of prod w(block size), plus record #blocks
    @lru_cache(None)
    def g(m):  # returns dict r -> weighted count
        if m==0: return {0:1}
        out={}
        for b in range(1,m+1):
            from math import comb
            for r,c in g(m-b).items():
                out[r+1]=out.get(r+1,0)+comb(m,b)*w(b)*c
        return out
    return g(m)
for q in range(2,8):
    a=f(q)
    cls=lambda b: a*f(b)                       # class: order on F_q, order on class
    inner=opart_sum(0,cls)                    # dummy
    def sup(s):                               # superclass of size s: eps * ordered partition into classes
        return 2*sum(opart_sum(s,cls).values())
    tot=sum((r+1)*c for r,c in opart_sum(q-1,sup).items())
    brute=tot//(q-1)
    closed=4*a*f(q-2)*((q+1)*a+1)*(3*a+1)**(q-3) if q>=3 else 8
    print(q, brute, closed, brute==closed)
