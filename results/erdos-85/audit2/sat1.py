import sys, time
from pysat.solvers import Solver
sys.path.insert(0,'.')
from gen_general import build
n,k=int(sys.argv[1]),int(sys.argv[2]); sym=len(sys.argv)>3 and sys.argv[3]=='sym'
cl,pool,info=build(n,k,sym=sym)
t=time.time()
with Solver(name='cadical153',bootstrap_with=cl) as s:
    r=s.solve()
    print('n=%d k=%d sym=%s D=%d gens=%d -> %s (%.1fs)'%(n,k,sym,len(info['D']),len(info['gens']),'SAT' if r else 'UNSAT',time.time()-t))
    if r:
        mdl=set(l for l in s.get_model() if l>0); E=[e for e,v in info['xvars'].items() if v in mdl]
        import itertools
        adj={i:set() for i in range(n)}
        for a,b in E: adj[a].add(b); adj[b].add(a)
        deg=set(len(adj[i]) for i in range(n))
        c4=any(len(adj[a]&adj[b])>1 for a,b in itertools.combinations(range(n),2))
        tri=set(sum(1 for y,z in itertools.combinations(adj[v],2) if z in adj[y]) for v in range(n))
        print('  verified: degrees',deg,'C4-free',not c4,'triangles/vertex',tri)
