"""Positive control: k=3. Structured+sym encoding must produce every isomorphism class of
C4-free cubic graphs with every vertex in exactly one triangle = truncations of simple cubic graphs on n/3 vertices."""
import sys, itertools, networkx as nx
from pysat.solvers import Solver
sys.path.insert(0,'.')
from gen_general import build
n=int(sys.argv[1]); k=3
cl,pool,info=build(n,k,sym=True); xv=info['xvars']; keys=list(xv)
sols=[]
with Solver(name='cadical153',bootstrap_with=cl) as s:
    while s.solve():
        mdl=set(l for l in s.get_model() if l>0); E=[e for e in keys if xv[e] in mdl]; sols.append(E)
        s.add_clause([-xv[e] if e in E else xv[e] for e in keys])
reps=[]
for E in sols:
    G=nx.Graph(E)
    assert all(d==3 for _,d in G.degree()) and G.number_of_nodes()==n
    if not any(nx.is_isomorphic(G,R) for R in reps): reps.append(G)
# expected: simple cubic graphs on n/3 vertices (all, incl. disconnected), truncated
m=n//3
if m>6: print("n=%d: sym solutions %d, iso classes found %d (known count of cubic graphs on %d vertices incl. disconnected: 6)"%(n,len(sols),len(reps),m)); sys.exit()
exp=[]
for E in itertools.combinations(itertools.combinations(range(m),2),3*m//2):
    H=nx.Graph(); H.add_nodes_from(range(m)); H.add_edges_from(E)
    if all(d==3 for _,d in H.degree()) and not any(nx.is_isomorphic(H,R) for R in exp): exp.append(H)
print('n=%d: sym solutions %d, iso classes found %d, expected (cubic graphs on %d vertices) %d'%(n,len(sols),len(reps),m,len(exp)))
