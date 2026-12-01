import sys; sys.path.insert(0,'.')
from kp_cegar import *
tests = [('K5',5,complete(5),1,True),('K6',6,complete(6),1,True),('K7',7,complete(7),1,False),
         ('K4,4',8,kbip(4,4),1,True),('K4,5',9,kbip(4,5),1,False),('K7',7,complete(7),2,True)]
for name,n,E,k,exp in tests:
    r = decide(n,E,k=k,time_limit=600)
    print(name,k,exp,r['result'],r['iters'],r['cuts'],r['time_s'],flush=True)
