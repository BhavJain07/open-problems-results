# "Perspective" convex minorant: G(P) = sum_j (∫psi_j dP)^2 / ∫omega dP, encoded via PSD k.
# Sufficient pointwise (cubic, symmetrised over 3 points) conditions on a grid.
import numpy as np, cvxpy as cp, itertools, sys
from sdp1 import h, grid
def kern(pr,X,Y):
    t,par=pr
    if t=='ex5': return X*Y+par**2*X*(1-X)*Y*(1-Y)
    if t=='ex4': return X*Y+par**2*(np.minimum(X,Y)-X*Y)
    if t=='ex4f':  # a(x)=par0+par1*x
        a=lambda z: np.clip(par[0]+par[1]*z,0,1)
        return X*Y+a(X)*a(Y)*(np.minimum(X,Y)-X*Y)
def feas(x, pr, w0, gam, slack=0.0):
    n=len(x); X,Y=np.meshgrid(x,x,indexing='ij')
    K=h(kern(pr,X,Y)); H0=h(X*Y); R=X*h(Y)+Y*h(X); w4=1-w0
    trip=np.array([t for t in itertools.combinations_with_replacement(range(n),3)])
    i,j,l=trip.T; T=len(trip)
    def lin(Mat):  # T x n matrix: Sym[Mat(a,b) omega(c)]
        A=np.zeros((T,n)); 
        np.add.at(A,(np.arange(T),l),Mat[i,j]); np.add.at(A,(np.arange(T),j),Mat[i,l]); np.add.at(A,(np.arange(T),i),Mat[j,l]); return A/3
    def kidx():
        B=np.zeros((T,n*n))
        for a,b in [(i,j),(i,l),(j,l)]: np.add.at(B,(np.arange(T),a*n+b),1/3)
        return B
    AK=lin(K); AM=lin(w0*H0-gam*R/2); B=kidx()
    om=cp.Variable(n,nonneg=True); k=cp.Variable((n,n),PSD=True); t=cp.Variable()
    kv=cp.vec(k,order='C')
    cons=[AK@om-B@kv>=0, AM@om+w4*(B@kv)>=t, cp.sum(om)==1]
    p=cp.Problem(cp.Maximize(t),cons+[t<=1]); p.solve(solver='CLARABEL')
    return p.status,t.value,om.value,k.value
if __name__=='__main__':
    x=np.unique(np.concatenate([grid(int(sys.argv[1])),np.linspace(0.67,0.71,5),np.geomspace(1e-5,1e-2,4)]))
    print(len(x))
    pr=('ex4',float(sys.argv[2]))
    for c in [0.3828,0.38289,0.3830]:
        for w0 in [0.70,0.75,0.80]:
            st,t,om,k=feas(x,pr,w0,1/(1-c)); print(c,w0,st,t,flush=True)
