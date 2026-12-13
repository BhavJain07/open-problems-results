# x-direction (armchair) transfer as a brickwork of 2-row gates acting on per-row states (s,a)
# s = spin at current column, a = [s equals spin at previous column]
import numpy as np, sys, time
from scipy.sparse.linalg import eigs, LinearOperator
def gate():
    g=np.zeros((4,4,4,4))   # g[new_y,new_y1,old_y,old_y1]
    for s0 in (0,1):
     for a0 in (0,1):
      for s1 in (0,1):
       for a1 in (0,1):
        v=int(s0==s1); opts=[]
        for s,a in ((s0,a0),(s1,a1)):
            c=a+v
            if c==0: opts.append([])
            elif c==1: opts.append([(s,1)])
            else: opts.append([(s,1),(1-s,0)])
        for n0 in opts[0]:
            for n1 in opts[1]:
                g[2*n0[0]+n0[1],2*n1[0]+n1[1],2*s0+a0,2*s1+a1]=1
    return g
G=gate()
def apply_layer(v,H,par):
    T=v.reshape((4,)*H)
    if par==1: T=np.moveaxis(T,0,-1)   # pairs (1,2),(3,4),...,(H-1,0)
    T=T.reshape((4,)*H)
    out=T
    for p in range(H//2):
        out=np.tensordot(G,out,axes=([2,3],[2*p,2*p+1]))  # new axes at front
        out=np.moveaxis(out,(0,1),(2*p,2*p+1))
    if par==1: out=np.moveaxis(out,-1,0)
    return out.reshape(-1)
def rho(H):
    N=4**H
    op=LinearOperator((N,N),matvec=lambda v: apply_layer(apply_layer(v,H,1),H,0),dtype=float)
    return eigs(op,k=1,which='LM',tol=1e-15,return_eigenvectors=False)[0].real
if __name__=="__main__":
    for H in range(int(sys.argv[1]),int(sys.argv[2])+1,2):
        t=time.time(); l=rho(H)
        print(H,"%.15f"%(np.log(l)/(2*H)),"%.1fs"%(time.time()-t),flush=True)
