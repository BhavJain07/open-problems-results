import sys, os
sys.path.insert(0, '../src')
import nh_proof as N
N.NHJET = os.path.abspath('nhjet_audit')
N.CACHE = os.path.abspath('cache_fresh'); os.makedirs(N.CACHE, exist_ok=True)
from flint import arb
for name,u0,r in [('g1',[1.21445265,0.0],1e-7),('g2',[2.80267256,0.0],1e-7),('g1 r=1e-6',[1.21445265,0.0],1e-6)]:
    R = N.report(name,u0,r)
    if R:
        K=R['K']; Ks=[K[i].intersection(arb(u0[i],r)) for i in range(2)]
        T,_=N.F(Ks,3)
        A=N.jac(T); print('  det DP enclosure', (A[0,0]*A[1,1]-A[0,1]*A[1,0]).str(12,radius=True))
        print('  A =', [[A[i,j].str(10,radius=True) for j in range(2)] for i in range(2)])
        for e in [(2,0),(1,1),(0,2),(3,0),(2,1),(1,2),(0,3)]:
            print('  coef',e,[T[i].coef(e).str(10,radius=True) for i in range(2)])
