# Free-fermion test: in a free-fermion transfer matrix, ratios lambda_i/lambda_0 multiply:
# lambda_i*lambda_j/lambda_0 is again an eigenvalue whenever i,j are distinct single-particle excitations.
import numpy as np
from probe import rows, mat
for W in [6,8,10,12]:
    R=rows(W); A=mat(R,0,W); B=mat(R,1,W)
    ev=np.linalg.eigvals(A@B); ev=ev[abs(ev)>1e-9*abs(ev).max()]
    ev=ev[np.argsort(-abs(ev))]; l0=ev[0]
    top=ev[1:9]; hits=0; tot=0
    for i in range(len(top)):
        for j in range(i+1,len(top)):
            t=top[i]*top[j]/l0; tot+=1
            if np.min(abs(ev-t))<1e-7*abs(l0): hits+=1
    print(W,len(ev),"product-closure hits %d/%d"%(hits,tot))
