# iTEBD (non-unitary) for left and right fixed points of the armchair column transfer
# + second-order estimator lambda = <phi|G1 G0|psi>/<phi|psi> per unit cell (2 rows x 2 columns = 4 sites)
import numpy as np, sys
from scipy.sparse.linalg import eigs, LinearOperator
from xgate import gate
G=gate().reshape(16,16)
d=4
def evolve(chi,gates,iters,seed=1,cut=1e-13):
    rng=np.random.default_rng(seed)
    GA=rng.random((d,1,1)); GB=rng.random((d,1,1)); lA=np.ones(1); lB=np.ones(1)
    for it in range(iters):
        for bond,g in gates:
            if bond==0: X,Y,lm,lo=GA,GB,lA,lB
            else:       X,Y,lm,lo=GB,GA,lB,lA
            th=np.einsum('a,iab,b,jbc,c->ijac',lo,X,lm,Y,lo)
            th=(g@th.reshape(16,-1)).reshape(d,d,len(lo),len(lo))
            M=th.transpose(2,0,3,1).reshape(len(lo)*d,len(lo)*d)
            U,S,V=np.linalg.svd(M,full_matrices=False)
            k=min(chi,int((S>S[0]*cut).sum()))
            S=S[:k]/np.linalg.norm(S[:k])
            U=U[:,:k].reshape(len(lo),d,k).transpose(1,0,2)/lo[None,:,None]
            V=V[:k,:].reshape(k,d,len(lo)).transpose(1,0,2)/lo[None,None,:]
            if bond==0: GA,GB,lA=U,V,S
            else:       GB,GA,lB=U,V,S
    A=np.einsum('iab,b->iab',GA,lA); B=np.einsum('iab,b->iab',GB,lB)
    return np.einsum('iab,jbc->ijac',A,B)   # cell tensor
def domeig(mv,n):
    if n<=2:
        M=np.array([mv(e) for e in np.eye(n)]).T; return max(np.linalg.eigvals(M),key=abs).real
    op=LinearOperator((n,n),matvec=mv,dtype=float)
    return eigs(op,k=1,which='LM',tol=1e-14,return_eigenvectors=False)[0].real
def estimate(Phi,Psi):
    # G1 = sum_k L_k (on B site) x R_k (on next A site)
    g4=G.reshape(4,4,4,4)            # [nB,nA,oB,oA]
    M=g4.transpose(0,2,1,3).reshape(16,16)
    U,S,V=np.linalg.svd(M); K=int((S>1e-12).sum())
    L=(U[:,:K]*S[:K]).reshape(4,4,K)      # [nB,oB,k]
    R=V[:K].reshape(K,4,4)                # [k,nA,oA]
    C=np.einsum('ijkl,klac->ijac',G.reshape(4,4,4,4),Psi)   # G0 on (A,B)
    D=np.einsum('kiI,jJm,IJac->ijakcm',R,L,C)               # [i,j,a,k,c,m]
    pa,pb=Phi.shape[2],Psi.shape[2]
    def mvT(v):
        v=v.reshape(pa,pb,K)
        return np.einsum('ijxy,xak,ijakcm->ycm',Phi,v,D,optimize=True).reshape(-1)
    def mv0(v):
        v=v.reshape(pa,pb)
        return np.einsum('ijxy,xa,ijac->yc',Phi,v,Psi,optimize=True).reshape(-1)
    return domeig(mvT,pa*pb*K)/domeig(mv0,pa*pb)
if __name__=="__main__":
    iters=int(sys.argv[1])
    for chi in map(int,sys.argv[2:]):
        Psi=evolve(chi,[(0,G),(1,G)],iters)
        Phi=evolve(chi,[(1,G.T),(0,G.T)],iters)
        lam=estimate(Phi,Psi)
        print(chi,"%.15f"%(np.log(lam)/4),flush=True)
