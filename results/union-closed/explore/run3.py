import numpy as np, time, sys
from sdp2 import solve
from sdp1 import grid
n=int(sys.argv[1])
x=np.unique(np.concatenate([grid(n), np.linspace(0.66,0.72,13)]))
for par in [0.6,0.8,1.0]:
    for rel in [False,True]:
        t=time.time(); print('ex5',par,rel,solve(protos=(('ex5',par),),rel=rel,x=x), round(time.time()-t,1),flush=True)
