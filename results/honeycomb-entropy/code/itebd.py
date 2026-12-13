# iTEBD power method for the infinite-height armchair transfer (brickwork of 2-row gates)
import numpy as np, sys
from xgate import gate
G=gate().reshape(16,16)
def run(chi,iters=4000,tol=1e-15):
    d=4
    GA=np.random.rand(d,1,1); GB=np.random.rand(d,1,1)
    lA=np.ones(1); lB=np.ones(1)
    logs=[]
    for it in range(iters):
        for bond in (0,1):   # bond 0: gate on (A,B) [layer par 0]; bond 1: gate on (B,A)
            if bond==0: X,Y,lm,lo=GA,GB,lA,lB
            else:       X,Y,lm,lo=GB,GA,lB,lA
            th=np.einsum('a,iab,b,jbc,c->ijac',lo,X,lm,Y,lo)
            th=(G@th.reshape(16,-1)).reshape(d,d,len(lo),len(lo))
            M=th.transpose(2,0,3,1).reshape(len(lo)*d,len(lo)*d)
            U,S,V=np.linalg.svd(M,full_matrices=False)
            k=min(chi,int((S>S[0]*1e-15).sum()))
            nrm=np.linalg.norm(S[:k]); S=S[:k]/nrm
            U=U[:,:k].reshape(len(lo),d,k).transpose(1,0,2)/lo[None,:,None]
            V=V[:k,:].reshape(k,d,len(lo)).transpose(1,0,2)/lo[None,None,:]
            if bond==0: GA,GB,lA=U,V,S
            else:       GB,GA,lB=U,V,S
            logs.append(np.log(nrm))
        if it>50 and it%50==0:
            f=np.mean(logs[-200:])
            yield it,f
for chi in map(int,sys.argv[1:]):
    prev=None
    for it,f in run(chi):
        # each gate norm: per gate ~ 2 sites (2 rows) per column step; per site ln/2
        s=f/2
        if prev is not None and abs(s-prev)<1e-13: break
        prev=s
    print(chi,it,"%.14f"%s,flush=True)
