import sys; sys.path.insert(0, __file__.rsplit('/',1)[0])
from indep import run
from trees_mine import all_trees
import itertools
def brute_contains(adj, nv, k, edges):
    for img in itertools.permutations(range(nv), k):
        if all(img[v] in adj[img[u]] for u, v in edges): return True
    return False
for (mode, n, k, dthr, cthr) in [('orig',8,4,2,8),('orig',8,5,4,4),('orig',9,5,4,5),('orig',10,6,5,5),('red',8,4,2,None),('red',10,5,3,None),('red',10,6,5,None),('red',12,6,4,None)]:
    out=[]
    for c, edges in all_trees(k).items():
        r = run(mode, n, k, edges, deg_thr=dthr, cnt_thr=cthr)
        if r[0]=='SAT':
            adj=[set(a) for a in r[3]]; nv=len(adj)
            assert not brute_contains(adj, nv, k, edges)
            out.append('SAT')
        else: out.append('UNSAT')
    print(mode, 'n',n,'k',k,'deg',dthr,'cnt',cthr, out)
