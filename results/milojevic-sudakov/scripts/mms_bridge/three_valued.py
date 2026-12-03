"""Exact minimum number of nonnegative k-sums over ALL vectors taking <=3 distinct values
(values 1=A>=B>=C, multiplicities n1,n2,n3>=1, sum zero), for given (n,k). Exact rationals."""
import sys
from fractions import Fraction as Fr
from math import comb
def min3(n,k):
    best=None; arg=None; star=comb(n-1,k-1)
    for n1 in range(1,n-1):
        for n2 in range(1,n-n1):
            n3=n-n1-n2
            trip=[(i1,i2,k-i1-i2) for i1 in range(0,min(n1,k)+1) for i2 in range(0,min(n2,k-i1)+1) if k-i1-i2<=n3]
            W=[comb(n1,a)*comb(n2,b)*comb(n3,c) for a,b,c in trip]
            co=[(a*n3-c*n1, b*n3-c*n2) for a,b,c in trip]  # sigma*n3 = c0 + B*c1
            lo=Fr(-n1,n2+n3); hi=Fr(1)
            pts={lo,hi}
            for c0,c1 in co:
                if c1!=0:
                    z=Fr(-c0,c1)
                    if lo<z<hi: pts.add(z)
            pts=sorted(pts); cand=pts+[(pts[i]+pts[i+1])/2 for i in range(len(pts)-1)]
            for B in cand:
                cnt=sum(w for w,(c0,c1) in zip(W,co) if c0+B*c1>=0)
                if best is None or cnt<best: best=cnt; arg=(n1,n2,n3,B)
    return best,star,arg
if __name__=="__main__":
    k=int(sys.argv[1])
    for n in map(int,sys.argv[2].split(',')):
        b,s,arg=min3(n,k)
        print(f"k={k} n={n}: min over <=3-valued = {b}, star C(n-1,k-1) = {s}, ratio {b/s:.5f}, {'OK' if b>=s else 'COUNTEREXAMPLE'}  at (n1,n2,n3,B)={arg[:3]},{arg[3]}",flush=True)
