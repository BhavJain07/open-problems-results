# armchair (x-direction) transfer on cylinders periodic in y with H rows: check spectrum
import numpy as np, itertools
def ok_site(s,l,r,v): return (s==l)+(s==r)+(s==v)>=2
def step(H,par):
    n=1<<H; S=n*n
    T=np.zeros((S,S))
    for a in range(n):
      for b in range(n):
        for c in range(n):
          good=True
          for y in range(H):
            sb=(b>>y)&1; vy=(y+1)%H if (par+y)%2==0 else (y-1)%H
            if not ok_site(sb,(a>>y)&1,(c>>y)&1,(b>>vy)&1): good=False;break
          if good: T[a*n+b,b*n+c]=1
    return T
for H in [4,6]:
    T0=step(H,0); T1=step(H,1); M=T0@T1
    ev=np.linalg.eigvals(M); l=max(abs(ev))
    print(H,"S/site=%.6f"%(np.log(l)/(2*H)),"max|Im|/rho=%.3f"%(abs(ev.imag).max()/l),"min Re/rho=%.3f"%(ev.real.min()/l))
