import numpy as np, cvxpy as cp, sys
from sdp1 import h, grid
from sdp2 import kern
def solve(x, pr, w0fix=None):
    n=len(x); X,Y=np.meshgrid(x,x,indexing='ij'); H0=h(X*Y); R=X*h(Y)+Y*h(X); one=np.ones(n)
    K=h(kern(pr[0],pr[1],X,Y))
    w0=cp.Variable(); g=cp.Variable(); k=cp.Variable((n,n),PSD=True); l=cp.Variable(n)
    Psi=k+(cp.reshape(l,(n,1),order='C')@one[None,:]+one[:,None]@cp.reshape(l,(1,n),order='C'))/2
    c1=Psi<=(1-w0)*K; c2=w0*H0+Psi>=g*R/2
    cons=[c1,c2,w0>=0,w0<=1]+([w0==w0fix] if w0fix is not None else [])
    p=cp.Problem(cp.Maximize(g),cons); p.solve(solver='CLARABEL')
    return 1-1/g.value, w0.value, c1.dual_value, c2.dual_value
x=np.unique(np.concatenate([grid(30), np.linspace(0.66,0.72,7), np.geomspace(1e-6,1e-2,5)]))
for w0 in [None,0.80,0.78]:
    c,w,d1,d2=solve(x,('ex4',0.3),w0)
    print('w0',w,'c',c)
    for name,d in [('K-side',d1),('M-side',d2)]:
        idx=np.argsort(-d.ravel())[:8]; 
        print(name,[(round(x[i//len(x)],4),round(x[i%len(x)],4),float('%.3g'%d.ravel()[i])) for i in idx])
