import sys, json, itertools; sys.path.insert(0,'.')
from kp_edgeins import *
# positive controls
rot = "0:1,2,3 1:0,4,5 2:0,6,7 3:0,7,8 4:1,8,9 5:1,9,6 6:2,5,10 7:2,11,3 8:3,12,4 9:4,12,10,5 10:6,9,11 11:7,10,12 12:8,11,9"
faces=json.load(open('../certs/cyclic7_P.json'))['faces']
E=set()
for f in faces:
    for a,b in itertools.combinations(f,2): E.add(tuple(sorted((a,b))))
print('G(P13)', len(E), decide(13, sorted(E), k=2, verbose=False, time_limit=1200), flush=True)
for name,n,E in [('K8-P3',8,[e for e in complete(8) if e not in [(0,1),(1,2)]]),('K8-2K2',8,[e for e in complete(8) if e not in [(0,1),(2,3)]])]:
    print(name, decide(n,E,k=2,verbose=False), flush=True)
for name,n,E,exp in [('K4,6',10,kbip(4,6),True),('K5,5',10,kbip(5,5),False),('K4,7',11,kbip(4,7),False)]:
    r=decide(n,E,k=2,verbose=False,time_limit=1500); r.pop('level_sizes',None); r.pop('dead_prefix_edges',None)
    print(name,'expected',exp,r, flush=True)
