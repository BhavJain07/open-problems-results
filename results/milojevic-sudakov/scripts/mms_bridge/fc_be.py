# Sparse/Bernoulli limit: F = sum w_i (B_i - p).  Normalized x_1 = a >= 2 sqrt(p(1-p)) w_1/||w||_2.
# Berry-Esseen (Shevtsova C=0.56): P[F>0] >= 1/2 - 0.56*(p^2+(1-p)^2)/(2p(1-p)) * a.
# Bad configuration has mu=P[F>0]<=p, so a >= a_BE := (1/2-p)*2p(1-p)/(0.56*(p^2+(1-p)^2)).
import numpy as np
from scipy.optimize import brentq
import fc_feasibility as F

def feasible_lb(T,kap,alb,na=161,nd=260):
    p=1/T; Q=(T-1)/T; r=1/(T-1); th=p*(1-p); K=max(3*th,1-3*th)
    disc=9-4*(1+r); wlo=(3-np.sqrt(disc))/(2*(1+r)); whi=min(1.0,(3+np.sqrt(disc))/(2*(1+r)))
    amax=min(1.0,1/kap)
    if alb>amax: return False
    A=np.linspace(alb,amax,na)[:,None,None]
    Dp=np.linspace(Q,4*K,nd)[None,:,None]; Dm=np.linspace(0,4*K,nd)[None,None,:]
    d=Dp+Dm; w=Dp/d; H=np.maximum(A,r)
    ok=(Dp>=Q+kap*A**2/(T*(T-1))-1e-12)&(Dp<=Q*H+d/T+1e-12)&(w>=wlo-1e-12)&(w<=whi+1e-12)
    m4=K*d**2-Dp**3; ok&=m4>=Dm**3-1e-12
    ok&=(Dm-A)<=np.cbrt(np.maximum(m4,0))*np.maximum(1-kap*A,0)**(2/3)+1e-12
    return bool(ok.any())

def kneed_lb(T,alb,lo=1.0,hi=6.0,tol=2e-3):
    if feasible_lb(T,hi,alb): return float('inf')
    while hi-lo>tol:
        m=(lo+hi)/2
        if feasible_lb(T,m,alb): lo=m
        else: hi=m
    return hi
print(" T     a_BE    kneed(+BE)  kavail(G=3rho-2rho^2)  kavail(G=1)  G_needed")
for T in [3.05,3.1,3.2,3.3,3.4,3.5,3.6,3.7,3.8]:
    p=1/T; aBE=(0.5-p)*2*p*(1-p)/(0.56*(p*p+(1-p)**2))
    kn=kneed_lb(T,aBE); rho=1/(T-1); Gc=3*rho-2*rho**2
    ka=F.kappa_avail(T,Gc); k1=F.kappa_avail(T,1.0)
    Gn=float('nan')
    if kn<float('inf') and k1>kn: Gn=brentq(lambda G:F.kappa_avail(T,G)-kn,0.3,1.0)
    print(f"{T:.2f}  {aBE:.4f}   {kn:7.3f}      {ka:7.3f}            {k1:7.3f}     {Gn:.4f} (Gconj {Gc:.4f})")
