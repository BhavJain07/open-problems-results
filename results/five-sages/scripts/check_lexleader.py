# Check the lex-leader encoding in symbreak.py: for random one-hot assignments A, the lex-max
# element of A's orbit (under S5 x Z2 x S3), extended by the "prefix equal" values for the chain
# variables, satisfies every symmetry-breaking clause of dlex53.cnf (clauses after d53's).
# Together with check_symmetry.py this shows: d53 SAT  =>  dlex53 SAT.
import itertools, random, json
from common import *
K=3; vs=all_views(5); vi={v:i for i,v in enumerate(vs)}
base_nc=int(open('../work/d53.cnf').readline().split()[3])
L=open('../work/dlex53.cnf').read().split('\n')
nv=int(L[0].split()[2])
lex=[list(map(int,l.split()[:-1])) for l in L[1+base_nc:] if l.strip()]
X={eval(k):v for k,v in json.load(open('../work/d53.cnf.map')).items()}
seq=[X[v][c] for v in vs for c in range(K)]
def act(v,pi,rev):
    x,Lf,R=v; m=lambda a: None if a is None else pi[a]
    if rev: Lf,R=R,Lf
    return (m(x),m(Lf),m(R))
G=[]
for pi in itertools.permutations(range(5)):
    for rev in (0,1):
        for tau in itertools.permutations(range(K)):
            G.append({X[v][c]:X[act(v,pi,rev)][tau[c]] for v in vs for c in range(K)})
rnd=random.Random(1)
for trial in range(4):
    A={X[v][c]:False for v in vs for c in range(K)}
    for v in vs: A[X[v][rnd.randrange(K) if trial<2 else 0]]=True   # trial>=2: highly symmetric input
    # image of A under g: (gA)[g(x)] = A[x]
    best=None
    for g in G:
        B={g[x]:A[x] for x in A}
        key=tuple(B[x] for x in seq)
        if best is None or key>best[0]: best=(key,B)
    B=best[1]
    # rebuild chain vars exactly as symbreak.py numbers them
    val=dict(B); cur=base_vars=300
    k=0
    for gi,g in enumerate(G[1:]):
        cur+=1; e=cur; val[e]=True
        for x in seq:
            y=g[x]
            if x==y: continue
            # constraint vector: seq >=lex image, image(x-position) value = B[g^-1 ...]; symbreak uses var y directly
            cur+=1; e2=cur; val[e2]=val[e] and (val[x]==val[y])
            e=e2
    assert cur==nv,(cur,nv)
    bad=sum(1 for c in lex if not any(val[abs(l)]==(l>0) for l in c))
    print('trial',trial,'violated symmetry-breaking clauses:',bad)
