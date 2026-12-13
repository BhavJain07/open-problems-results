from tm import *
for W in [12,16,20]:
    R,beta,idx=setup(W); inv=np.argsort(idx)
    mv=lambda v: applyA(applyA(v[inv],beta,W)[idx],beta,W)
    op=LinearOperator((len(R),)*2,matvec=mv,dtype=float)
    ev=eigs(op,k=8,which='LM',return_eigenvectors=False,tol=1e-10)
    ev=sorted(ev,key=lambda z:-abs(z)); l1=abs(ev[0])
    print(W,["%.4f%+.4fi"%((z/l1).real,(z/l1).imag) for z in ev[1:6]], "xi(2rows)=%.3f"%(-1/np.log(abs(ev[1])/l1)))
