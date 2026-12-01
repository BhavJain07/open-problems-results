# heavy weights (k) + n equal light weights; numeric search for small P - p
import numpy as np, sys
from scipy.stats import binom
rng=np.random.default_rng(int(sys.argv[2]) if len(sys.argv)>2 else 1)
def P(h,n,lt,p):
    k=len(h); S=np.array([[(s>>i)&1 for i in range(k)] for s in range(1<<k)])
    Hs=S@h; pr=p**S.sum(1)*(1-p)**(k-S.sum(1))
    if n==0: return pr[Hs>=p-1e-12].sum()
    l=lt/n; j=np.arange(n+1); pj=binom.pmf(j,n,p)
    tot=0
    for hv,q in zip(Hs,pr):
        need=p-hv
        tot+=q*pj[j*l>=need-1e-12].sum()
    return tot
def search(p,k,iters=3000):
    best=(9,None)
    for r in range(20):
        n=int(rng.choice([0,1,2,3,5,8,13,20,40,80,150]))
        h=rng.uniform(0.3,1,k)*p
        if h.sum()>=1: h=h/h.sum()*rng.uniform(0.5,0.999)
        lt=1-h.sum()
        if n==0 and lt>1e-9: continue
        if n>0 and lt/n>=p: continue
        g=P(h,n,lt,p)-p
        sc=0.1
        for it in range(iters):
            h2=np.clip(h*(1+rng.normal(0,sc,k)),1e-6,p*(1-1e-9))
            n2=n if n==0 else max(1,n+int(rng.integers(-2,3)))
            if h2.sum()>=1 or (n2==0): continue
            lt2=1-h2.sum()
            if lt2/n2>=p: continue
            g2=P(h2,n2,lt2,p)-p
            if g2<=g: h,n,lt,g=h2,n2,lt2,g2
            if it%600==599: sc*=0.5
        if g<best[0]: best=(g,(np.sort(h)[::-1],n,lt))
    return best
for p in [float(x) for x in sys.argv[1].split(',')]:
    for k in [1,2,3,4,5]:
        g,(h,n,lt)=search(p,k)
        print(f"p={p} k={k} gap={g:.6f} h={np.round(h,4)} n={n} light={lt:.4f}",flush=True)
