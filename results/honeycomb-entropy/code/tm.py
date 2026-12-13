# Cylinder transfer matrix for the J2=-1/4 ground-state SFT (brick-wall rows, width W periodic)
import numpy as np, sys, time
from scipy.sparse.linalg import eigs, LinearOperator
def valid_rows(W):
    m=np.arange(1<<W,dtype=np.int64)
    bit=lambda k:(m>>(k%W))&1
    ok=np.ones(len(m),bool)
    for x in range(W):
        ok&=(bit(x-1)==bit(x))|(bit(x+1)==bit(x))
    return m[ok]
def setup(W):
    R=valid_rows(W)
    beta=np.zeros(len(R),np.int64)   # even-column local states, base 4
    for k,x in enumerate(range(0,W,2)):
        s=(R>>x)&1; l=(R>>((x-1)%W))&1; r=(R>>((x+1)%W))&1
        inter=((l==s)&(r==s)).astype(np.int64)
        beta+= (s*2+inter)<<(2*k)
    rot=((R>>1)|((R&1)<<(W-1)))   # cyclic shift by one column
    idx=np.searchsorted(R,rot)
    return R,beta,idx
# local kernel c over states (s,i): index s*2+i
C=np.zeros((4,4))
for a in range(4):
    for b in range(4):
        C[a,b]= 1.0 if ((a&1) and (b&1)) or (a>>1)==(b>>1) else 0.0
def applyA(v,beta,W):
    h=W//2
    w=np.bincount(beta,weights=v,minlength=4**h)
    T=w.reshape((4,)*h)
    for k in range(h):
        T=np.tensordot(C,T,axes=([1],[h-1]))  # C symmetric; cycles axes
    return T.reshape(-1)[beta]
def rho(W,tol=1e-14):
    R,beta,idx=setup(W)
    inv=np.argsort(idx)
    def mv(v):
        # B = P A P^-1 ; compute A B v
        u=applyA(v[inv],beta,W)[idx]  # one of P, P^-1; spectrum same either way
        return applyA(u,beta,W)
    op=LinearOperator((len(R),len(R)),matvec=mv,dtype=float)
    val=eigs(op,k=1,which='LM',tol=tol,return_eigenvectors=False)[0]
    return len(R),val
if __name__=="__main__":
    for W in range(int(sys.argv[1]),int(sys.argv[2])+1,2):
        t=time.time(); n,lam=rho(W)
        print(W,n,"%.15f"%(np.log(lam.real)/(2*W)),"%.1fs"%(time.time()-t),flush=True)
