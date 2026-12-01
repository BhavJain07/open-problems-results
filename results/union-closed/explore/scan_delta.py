import numpy as np
tau=(1409/2000)**2
def H(x): return -x*np.log(x)-(1-x)*np.log1p(-x)
def G(u): x=np.exp(-u); return np.exp(u)*(-x*np.log(x)-(-np.expm1(-u))*np.log(-np.expm1(-u)))
def W0(u):
    x=np.exp(-u); g=x*x*(1+tau*(1-x)**2); return np.exp(2*u)*H(g)
def F0(s,S,m,d):
    al=1/(2*m)+d; be=1-al
    return al*G(s+S)-(G(s)+G(S))/(2*m)+be*np.sqrt(W0(s)*W0(S))
t=np.geomspace(2**-11,17,1500); xi=np.linspace(0,15/17,600)
T,XI=np.meshgrid(t,xi,indexing='ij'); s=T*(1-XI); S=T*(1+XI)
for c in [0.38288,0.382884]:
    m=1-c
    for d in [0,2e-6,5e-6,1e-5]:
        al=1/(2*m)+d; be=1-al
        case1=(8*be/5)*np.sqrt(178/25)-1/(2*m)
        f=F0(s,S,m,d); i=np.unravel_index(np.argmin(f),f.shape)
        print(c,d,'min F0=%.3e at t=%.4f xi=%.4f'%(f[i],T[i],XI[i]),'case1 margin %.2e'%case1)
