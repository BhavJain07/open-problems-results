"""Independent FREE encoding (no structure fixing, no symmetry breaking): k-regular, C4-free, every vertex in
exactly (k-1)/2 triangles. Optional: --lex0-free mode none. Used to cross-check SAT/UNSAT of the structured encoding."""
import sys, itertools, time
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver
n,k=int(sys.argv[1]),int(sys.argv[2]); s_=(k-1)//2
pool=IDPool(); x=lambda i,j: pool.id(('x',min(i,j),max(i,j)))
cl=[]
for q in itertools.combinations(range(n),4):
    a,b,c,d=q
    for p,r,s,t in ((a,b,c,d),(a,b,d,c),(a,c,b,d)): cl.append([-x(p,r),-x(r,s),-x(s,t),-x(t,p)])
for i in range(n):
    cl+=CardEnc.equals([x(i,j) for j in range(n) if j!=i],bound=k,vpool=pool,encoding=EncType.seqcounter).clauses
T={}
for tr in itertools.combinations(range(n),3):
    t=pool.id(('T',)+tr); T[tr]=t; a,b,c=tr
    cl+=[[-t,x(a,b)],[-t,x(a,c)],[-t,x(b,c)],[t,-x(a,b),-x(a,c),-x(b,c)]]
for v in range(n):
    cl+=CardEnc.equals([T[tr] for tr in T if v in tr],bound=s_,vpool=pool,encoding=EncType.seqcounter).clauses
# harmless WLOG: vertex 0 adjacent to 1..k
for j in range(1,n): cl.append([x(0,j)] if j<=k else [-x(0,j)])
t0=time.time()
with Solver(name='cadical153',bootstrap_with=cl) as S:
    r=S.solve(); print('FREE n=%d k=%d -> %s (%.1fs)'%(n,k,'SAT' if r else 'UNSAT',time.time()-t0))
