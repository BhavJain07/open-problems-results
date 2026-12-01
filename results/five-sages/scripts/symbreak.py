"""Append lex-leader symmetry-breaking clauses to a CNF made by gencnf.py (without --prec).
usage: symbreak.py in.cnf out.cnf S K [maxlen] [order]
Group: name perms x reversal x symbol perms. Constraint: X >=lex g(X) for every g != id,
over boolean vars X[v][c] in order (views in all_views order, then symbols)."""
import sys, itertools, json
from common import *
inp,out,S,K=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
maxlen=int(sys.argv[5]) if len(sys.argv)>5 else 10**9
order=sys.argv[6] if len(sys.argv)>6 else 'view'
lines=open(inp).read().split('\n')
nv,nc=map(int,lines[0].split()[2:4])
body=[l for l in lines[1:] if l.strip()]
X={eval(k):v for k,v in json.load(open(inp+'.map')).items()}
vs=all_views(S)
if order=='endfirst':
    vs=sorted(vs,key=lambda v:(0 if (v[1] is None or v[2] is None) else 1, ))
seq=[X[v][c] for v in vs for c in range(K)]
cl=[]
def act(v,pi,rev):
    x,L,R=v
    m=lambda a: None if a is None else pi[a]
    if rev: L,R=R,L
    return (m(x),m(L),m(R))
for pi in itertools.permutations(range(S)):
    for rev in (0,1):
        for tau in itertools.permutations(range(K)):
            if pi==tuple(range(S)) and not rev and tau==tuple(range(K)): continue
            # image variable of X[v][c] is X[g v][tau c]; we require seq >=lex image(seq)
            img={X[v][c]:X[act(v,pi,rev)][tau[c]] for v in vs for c in range(K)}
            nv+=1; e=nv; cl.append([e])
            n=0
            for x in seq:
                y=img[x]
                if x==y: continue
                n+=1
                if n>maxlen: break
                cl.append([-e,x,-y])
                nv+=1; e2=nv
                cl.append([-e,x,e2]); cl.append([-e,-x,-y,e2])
                e=e2
with open(out,'w') as f:
    f.write(f"p cnf {nv} {len(body)+len(cl)}\n")
    for l in body: f.write(l+"\n")
    for c in cl: f.write(" ".join(map(str,c))+" 0\n")
print(nv,len(body)+len(cl),file=sys.stderr)
