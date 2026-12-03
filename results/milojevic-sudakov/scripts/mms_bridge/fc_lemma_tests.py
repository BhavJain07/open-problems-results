"""Randomized exact-enumeration tests of Fan-Chen's general inequalities (valid for ALL normalized vectors).
Any violation => error in FC.  Passing = evidence only."""
import numpy as np, itertools, sys
from math import comb
rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 1)
def ksets(N,k):
    return np.array(list(itertools.combinations(range(N),k)),dtype=np.int64)
cache={}
def gen(N):
    t=rng.integers(6)
    if t==0: x=rng.normal(size=N)
    elif t==1: x=rng.exponential(size=N)*rng.choice([-1,1],size=N)
    elif t==2: x=-np.ones(N); x[:rng.integers(1,4)]=rng.uniform(1,N,size=None)  # few positives
    elif t==3: x=np.ones(N); x[:rng.integers(1,4)]=-rng.uniform(1,N)          # few negatives
    elif t==4: x=rng.standard_cauchy(size=N)
    else:
        a=rng.integers(1,N); x=np.r_[np.full(a,N-a+0.0),np.full(N-a,-float(a))]+1e-3*rng.normal(size=N)
    return x
viol={}
def chk(name,cond):
    if not cond: viol[name]=viol.get(name,0)+1
ntest=0
for it in range(4000):
    N=int(rng.integers(7,17)); k=int(rng.integers(2,max(3,N//2+1)))
    if comb(N,k)>12000: continue
    key=(N,k)
    if key not in cache: cache[key]=ksets(N,k)
    S=cache[key]
    x=np.sort(gen(N))[::-1].astype(float)
    x=x-x.mean()
    f=x[S].sum(1)
    if np.min(np.abs(f))<1e-9: continue
    Fp=np.maximum(f,0); Y=np.maximum(-f,0)
    lam=k*(N-k)/(N*(N-1)); sc=lam/Fp.mean(); x*=sc; f*=sc; Fp*=sc; Y*=sc
    ntest+=1
    d=(x**2).sum(); p=k/N; q=1-p; v=1/k; r=k/(N-k)
    chk("EF2=lam d",abs((f**2).mean()-lam*d)<1e-8*max(1,lam*d))
    chk("|x|<=1",np.all(np.abs(x)<=1+1e-9))
    star=(S==0).any(1)
    beta=(f[star]<0).mean(); bh=(N-1)*beta/k; x1=x[0]
    chk("x1*bh<=1",x1*bh<=1+1e-9)
    s=k*x1/(k-1)
    lhs=(1-v)*np.maximum(Y-s,0).mean(); mid=(N-1)/N*np.maximum(-f[star],0).mean(); rhs=lam*(1-x1*bh)
    chk("slack1",lhs<=mid+1e-9); chk("slack2",mid<=rhs+1e-9)
    mu=(f>0).mean(); gam=(f[~star]>0).mean()
    dp=(Fp**2).mean()/lam; dm=(Y**2).mean()/lam
    for h in [0,0.3,(N-k)/(N-1),1,2,rng.uniform(-2,3)]:
        chk("cond-x",dp>=2*h-mu*h*h/lam+(N-1)/N*gam*(x1-v*h)**2-1e-9)
    for H in [max(x1,(k-1)/(N-k)),max(x1,(k-1)/(N-k))*1.7+0.1]:
        chk("refex",dp<=(N-k)/(N-1)*H+(mu+r/((N-1)*H))*d+1e-9)
    if N>2*k:
        w=dp/d; t=mu/p
        chk("disjoint-w",1+(1+r)*w*w<=(2+r+t*(1-r))*w+1e-9)
    chk("half-count",( (f>=0).mean() )>=min(k,N-k)/(2*(N-1))-1e-12)
    if N>=4:
        th=(k-1)*(N-k-1)/((N-2)*(N-3)); A=(x**4).sum()
        K=3*th+(1-6*th)*A/d**2
        chk("4th moment",abs((f**4).mean()/(lam*d*d)-K)<1e-7*max(1,K))
        chk("EY4",(Y**4).mean()/lam<=K*d*d-dp**3+1e-9); chk("d<=4K",d<=4*K+1e-9)
        if k>=2:
            lhsH=dm-s; rhsH=((Y**4).mean()/lam)**(1/3)*(max(1-x1*bh,0)/(1-v))**(2/3)
            chk("tail-interp",lhsH<=rhsH+1e-9)
    # pair-count / joint, with g replaced by the actual min over B in calB
    n=N
    if n>=4*k and beta>0:
        negstar=S[star & (f<0)]
        b=len(negstar); c=int(((f>=0)&~star).sum())
        geff=None
        for T in negstar:
            mask=np.ones(n,bool); mask[T]=False
            cnt=int(((f>=0)&~(~mask[S]).any(1)).sum())
            geff=cnt if geff is None else min(geff,cnt)
        chk("joint",b*geff<=c*comb(n-k-1,k-1))
        bb=b/comb(n-1,k-1); rr=k/(n-k)
        lhsP=b/max(b,c)*geff/comb(n-k-1,k-1)
        chk("pair-count",lhsP<=(1+rr)/8*(1+4*rr+(8-9*rr)*bb)+1e-12)
print("tests:",ntest,"violations:",viol if viol else "none")
