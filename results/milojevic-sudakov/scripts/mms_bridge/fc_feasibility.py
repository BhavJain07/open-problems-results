"""
Asymptotic (k->oo, v=1/k->0) feasibility study of Fan-Chen's architecture at T=n/k in (3,4].
Unknowns for a hypothetical bad normalized vector (b>0, c<=b, so t=mu/p<=1; set t=1, which only weakens):
  a=x_1 in [0,1/kappa], d_+, d_- >= 0, d=d_++d_-.
Constraints (FC eq numbers):
 (L)  d_+ >= Q + kappa a^2/(T(T-1))                 [conditional-x with h=Q, star-second, beta-hat>=kappa]
 (U)  d_+ <= Q*H + d/T,  H=max(a, 1/(T-1))          [refex / star-second, t=1]
 (W)  1+(1+r)w^2 <= 3w,  w=d_+/d, r=1/(T-1)         [disjoint-w, t=1]
 (Ho) d_- - a <= (K d^2 - d_+^3)^{1/3} (1-kappa a)^{2/3}, K=max(3th,1-3th), th=(1/T)(1-1/T) [tail-interp+split]
 (M4) K d^2 >= d_+^3 + d_-^3                         [split]
kappa_needed(T) := inf{kappa : system infeasible}.  (grid evidence, not proof)
Gate (count-linear before AM-GM, k->oo, valid for any r<1/2 when c<=b):
   G <= (1+om) beta + (1+r)/2 sqrt(r(1-beta)(1-r beta)),  om=r(1-r)/2,  r = k/(n-k) -> 1/(T-1)
 where G = g(n-k,k)/C(n-k-1,k-1) (or the sparse-class analogue).  kappa_avail = T*beta_min.
"""
import numpy as np
from scipy.optimize import brentq

def feasible(T,kap,na=161,nd=260):
    p=1/T; Q=(T-1)/T; r=1/(T-1); th=p*(1-p); K=max(3*th,1-3*th)
    # W: roots of (1+r)w^2-3w+1
    disc=9-4*(1+r); wlo=(3-np.sqrt(disc))/(2*(1+r)); whi=min(1.0,(3+np.sqrt(disc))/(2*(1+r)))
    amax=min(1.0,1/kap)
    A=np.linspace(0,amax,na)[:,None,None]
    Dp=np.linspace(Q,4*K,nd)[None,:,None]
    Dm=np.linspace(0,4*K,nd)[None,None,:]
    d=Dp+Dm; w=Dp/d
    H=np.maximum(A,r)
    c1=Dp>=Q+kap*A**2/(T*(T-1))-1e-12
    c2=Dp<=Q*H+d/T+1e-12
    c3=(w>=wlo-1e-12)&(w<=whi+1e-12)
    m4=K*d**2-Dp**3
    c4=m4>=Dm**3-1e-12
    rhs=np.cbrt(np.maximum(m4,0))*np.maximum(1-kap*A,0)**(2/3)
    c5=(Dm-A)<=rhs+1e-12
    ok=c1&c2&c3&c4&c5
    if ok.any():
        i=np.argwhere(ok)[0]
        return True,(float(A[i[0],0,0]),float(Dp[0,i[1],0]),float(Dm[0,0,i[2]]))
    return False,None

def kappa_needed(T,lo=1.0,hi=4.0,tol=2e-3):
    if feasible(T,hi)[0]: return float('inf')
    while hi-lo>tol:
        mid=(lo+hi)/2
        if feasible(T,mid)[0]: lo=mid
        else: hi=mid
    return hi

def kappa_avail(T,G):
    r=1/(T-1); om=r*(1-r)/2
    f=lambda b:(1+om)*b+(1+r)/2*np.sqrt(max(r*(1-b)*(1-r*b),0))-G
    if f(0)>=0: return 0.0
    if f(1)<0: return float('inf')  # G unattainable -> contradiction outright
    return T*brentq(f,0,1)

def bhat_3neg(T):  # beta-hat of MS/BM 3-negatives vector, k->oo
    return T*(1-(1-1/T)**3)

alpha=3.1478990357047887
if __name__=="__main__":
    print("sanity T=4: feasible at kappa=16/9?",feasible(4.0,16/9)[0], " kappa_needed(4)=",round(kappa_needed(4.0),3))
    print(" T   kneed  | kavail: G=1/2  G=41/54  G=3rho-2rho^2  G=1 | bhat_3neg")
    for T in [3.02,3.05,3.1,3.1479,3.2,3.3,3.4,3.5,3.6,3.7,3.8,3.9,4.0]:
        rho=1/(T-1); Gs=3*rho-2*rho**2
        kn=kappa_needed(T)
        ka=[kappa_avail(T,G) for G in (0.5,41/54,Gs,1.0)]
        print(f"{T:5.3f} {kn:6.3f} | "+"  ".join(f"{x:6.3f}" for x in ka)+f" | {bhat_3neg(T):6.3f}  (Gsparse={Gs:.3f})")
