import numpy as np
def F(v,a):
    kap=16/9+v; Q=(3+v)/4; P=1/(4+v)+v/(4*a*(3+v)); X=185/252+v/6+2*a/21
    d0=(X-Q*a)/P
    return ((1-v)*(d0-X)-a)**3-9/16*(1-v)*d0**2*(1-kap*a)**2, X-Q*a, P
V=np.linspace(0,1/7,1201)[:,None]; t=np.linspace(0,1,2001)[None,:]
amax=9/(16+9*V); A=3/11+t*(amax-3/11)
val,xq,P=F(V,A)
i=np.unravel_index(np.argmin(val),val.shape)
print("min F =",val.min(),"at v=",V[i[0],0],"a=",A[i]," min(X-Qa)=",xq.min()," P range",P.min(),P.max())
# also the H0 claim: 4 <= 4v+79v^2+21v^3 impossible on [0,1/7]
v=1/7; print("4v+79v^2+21v^3 at 1/7 =",4*v+79*v*v+21*v**3)
