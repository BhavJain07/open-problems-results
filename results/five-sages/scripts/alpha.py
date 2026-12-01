from common import *
import itertools,sys
R=rows(5); n=len(R)
adj=[0]*n
for i,j in itertools.combinations(range(n),2):
    if any(view(R[i],x)==view(R[j],x) for x in range(5)):
        adj[i]|=1<<j; adj[j]|=1<<i
print('degrees',set(bin(a).count('1') for a in adj))
# max independent set = max clique in complement
full=(1<<n)-1
cadj=[(full^adj[i])&~(1<<i) for i in range(n)]
best=0
def expand(R_,P,size):
    global best
    if P==0:
        if size>best: best=size; print('best',best,flush=True)
        return
    # coloring bound
    if size+bin(P).count('1')<=best: return
    while P:
        if size+bin(P).count('1')<=best: return
        v=(P&-P).bit_length()-1
        expand(None,P&cadj[v],size+1)
        P&=~(1<<v)
expand(None,full,0)
print('alpha',best)
