# Hastings-form iTEBD (no inverses) for left/right fixed points; second-order estimator from itebd2
import numpy as np, sys
from itebd2 import G, estimate, d
def evolve(chi,gates,iters,seed=1,cut=1e-14,canon_every=1):
    rng=np.random.default_rng(seed)
    BA=rng.random((d,1,1)); BB=rng.random((d,1,1)); lA=np.ones(1); lB=np.ones(1)
    for it in range(iters):
        for bond,g in gates:
            if bond==0: X,Y,lo=BA,BB,lB
            else:       X,Y,lo=BB,BA,lA
            th=np.einsum('iab,jbc->ijac',X,Y)
            th=(g@th.reshape(16,-1)).reshape(d,d,X.shape[1],Y.shape[2])
            th2=np.einsum('a,ijac->ijac',lo,th)
            M=th2.transpose(2,0,3,1).reshape(X.shape[1]*d,Y.shape[2]*d)
            U,S,V=np.linalg.svd(M,full_matrices=False)
            k=min(chi,int((S>S[0]*cut).sum()))
            nrm=np.linalg.norm(S[:k]); S=S[:k]/nrm
            Vk=V[:k].reshape(k,Y.shape[2],d).transpose(2,0,1)      # new right tensor [j,k,c]
            Xn=np.einsum('ijac,jkc->iak',th,Vk)/nrm                 # new left tensor
            if bond==0: BA,BB,lA=Xn,Vk,S
            else:       BB,BA,lB=Xn,Vk,S
    return np.einsum('iab,jbc->ijac',BA,BB)
if __name__=="__main__":
    iters=int(sys.argv[1])
    for chi in map(int,sys.argv[2:]):
        Psi=evolve(chi,[(0,G),(1,G)],iters)
        Phi=evolve(chi,[(1,G.T),(0,G.T)],iters)
        print(chi,"%.15f"%(np.log(estimate(Phi,Psi))/4),"rayleigh %.10f"%(np.log(estimate(Psi,Psi))/4),flush=True)
