import numpy as np, sys
from persp import feas
from sdp1 import grid
x=np.unique(np.concatenate([grid(int(sys.argv[1])),np.linspace(0.67,0.71,5),np.geomspace(1e-5,1e-2,4)]))
pr=(sys.argv[2],float(sys.argv[3]))
for c in [0.3827,0.38289,0.3830]:
    for w0 in [0.76,0.79,0.81,0.83,0.86]:
        st,t,om,k=feas(x,pr,w0,1/(1-c)); print(c,w0,st,'%.3g'%t,flush=True)
