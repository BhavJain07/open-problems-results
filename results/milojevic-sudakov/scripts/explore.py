import numpy as np, sys
rng=np.random.default_rng(int(sys.argv[3]) if len(sys.argv)>3 else 0)
def tables(m):
    S=np.array([[ (s>>i)&1 for i in range(m)] for s in range(1<<m)],dtype=float)
    return S, S.sum(1)
def gap(w,p,S,k,m):
    X=S@w
    pr=(p**k)*((1-p)**(m-k))
    return pr[X>=p-1e-15].sum()-p
def search(m,p,iters=4000):
    S,k=tables(m)
    best=(9,None)
    for r in range(30):
        w=rng.dirichlet(np.ones(m)*rng.choice([0.3,1,3]))
        if w.max()>=p: continue
        g=gap(w,p,S,k,m)
        sc=0.05
        for it in range(iters):
            w2=np.abs(w+rng.normal(0,sc,m)*w.max()); w2/=w2.sum()
            if w2.max()>=p: continue
            g2=gap(w2,p,S,k,m)
            if g2<=g: w,g=w2,g2
            if it%500==499: sc*=0.6
        if g<best[0]: best=(g,np.sort(w)[::-1])
    return best
m=int(sys.argv[1]); 
for p in [float(x) for x in sys.argv[2].split(',')]:
    if m*p<=1: print(m,p,'trivial'); continue
    g,w=search(m,p)
    print(m,p,round(g,6),np.round(w,4))
