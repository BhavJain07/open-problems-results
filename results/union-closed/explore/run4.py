import numpy as np, time, sys
from sdp2 import solve
from sdp1 import grid
n=int(sys.argv[1])
x=np.unique(np.concatenate([grid(n), np.linspace(0.66,0.72,13), np.geomspace(1e-6,1e-2,8)]))
for protos in [(('ex4',0.3),),(('ex4',0.5),),(('ex4',0.7),),(('ex5',0.8),('ex4',0.4)),(('ex5',0.85),('ex4',0.2))]:
    for rel in [False,True]:
        t=time.time(); print(protos,rel,solve(protos=protos,rel=rel,x=x), round(time.time()-t,1),flush=True)
