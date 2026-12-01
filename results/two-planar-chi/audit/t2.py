import sys; sys.path.insert(0,'.')
from kp_edgeins import *
tests = [('K5',5,complete(5),1,True),('K6',6,complete(6),1,True),('K7',7,complete(7),1,False),
         ('K4,4',8,kbip(4,4),1,True),('K4,5',9,kbip(4,5),1,False),('K3,6',9,kbip(3,6),1,True),('K3,7',10,kbip(3,7),1,False),
         ('K7',7,complete(7),2,True),('K8',8,complete(8),2,False)]
for name,n,E,k,exp in tests:
    r = decide(n,E,k=k,time_limit=900,verbose=False)
    print(name,k,'expected',exp,r,flush=True)
