from itebd2 import *
import scipy.sparse.linalg as sl
for chi in [4,8,16]:
    Psi=evolve(chi,[(0,G),(1,G)],300)
    Phi=evolve(chi,[(1,G.T),(0,G.T)],300)
    for nm,P in (("psi",Psi),("phi",Phi)):
        pa=P.shape[2]
        mv=lambda v: np.einsum('ijxy,xa,ijac->yc',P,v.reshape(pa,pa),P).reshape(-1)
        M=np.array([mv(e) for e in np.eye(pa*pa)]).T
        ev=sorted(np.linalg.eigvals(M),key=lambda z:-abs(z))[:3]
        print(chi,nm,pa,np.round(ev,6), "maxabs",abs(P).max())
    print("psi->psi rayleigh", np.log(estimate(Psi,Psi))/4, "phi/psi", estimate(Phi,Psi))
