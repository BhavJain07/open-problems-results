import numpy as np, cvxpy as cp, sys
from sdp1 import h, grid
def kern(proto,par,X,Y):
    if proto=='ex5': return X*Y+par**2*X*(1-X)*Y*(1-Y)
    if proto=='ex4': return X*Y+par**2*(np.minimum(X,Y)-X*Y)
def solve(n=60, protos=(('ex5',1.0),), rel=True, x=None):
    if x is None: x=grid(n)
    n=len(x); X,Y=np.meshgrid(x,x,indexing='ij')
    H0=h(X*Y); R=X*h(Y)+Y*h(X); one=np.ones(n)
    w0=cp.Variable(); g=cp.Variable(); tot=w0*H0; cons=[w0>=0]; ws=[]
    for pr in protos:
        K=h(kern(pr[0],pr[1],X,Y)); w=cp.Variable(); ws.append(w)
        k=cp.Variable((n,n),PSD=True); l=cp.Variable(n)
        Psi=k+(cp.reshape(l,(n,1),order='C')@one[None,:]+one[:,None]@cp.reshape(l,(1,n),order='C'))/2
        cons+=[Psi<=w*K,w>=0]
        if not rel: cons.append(l==0)
        tot=tot+Psi
    cons+=[w0+sum(ws)==1, tot>=g*R/2]
    p=cp.Problem(cp.Maximize(g),cons); p.solve(solver='CLARABEL')
    return 1-1/g.value, w0.value
if __name__=='__main__':
    n=int(sys.argv[1])
    for par in [0.8,1.0]:
        for rel in [False,True]:
            print('ex5',par,rel,solve(n,(('ex5',par),),rel))
