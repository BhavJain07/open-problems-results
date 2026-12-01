import sys, json, random; sys.path.insert(0,'.')
from kp_edgeins import *
C=json.load(open('dead_prefix_classes.json'))
mode=sys.argv[1]; tl=float(sys.argv[2])
for c in C:
    n=c['n']; E=[tuple(e) for e in c['edges']]
    res=[]
    for seed in ([None,1,2] if mode=='simple' else [None]):
        order=None
        if seed is not None:
            rnd=random.Random(seed); adj={v:set() for v in range(n)}
            for a,b in E: adj[a].add(b); adj[b].add(a)
            order=[rnd.randrange(n)]
            while len(order)<n:
                cand=[v for v in range(n) if v not in order and adj[v]&set(order)]
                order.append(rnd.choice(cand))
        r=decide(n,E,k=2,mode=mode,time_limit=tl,verbose=False,order=order)
        res.append((seed,r['result'],r['time_s'],r['nodes']))
    print(json.dumps(dict(cls=c['cls'],n=n,m=len(E),mode=mode,runs=res)),flush=True)
