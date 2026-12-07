# Independent exploration of level 1 for (3,8,11): direct rank computations.
from itertools import combinations
H=[1,2,4,8,16,32,62,64,93,128,155]; s=11; k=5
def rank(vs):
    b=[]
    for v in vs:
        for x in b: v=min(v,v^x)
        if v: b.append(v)
    return len(b)
# sanity level 0
assert all(rank([H[j] for j in c])==len(c) for r in range(1,6) for c in combinations(range(s),r))
D={}
for j in range(s):
    others=[i for i in range(s) if i!=j]
    dom=set()
    for v in range(256):
        if rank([H[j],v])<2: continue
        if all(rank([H[j],v]+[H[i] for i in c])==5 for c in combinations(others,3)):
            dom.add(min(v,v^H[j]))
    D[j]=sorted(dom)
    print(j, len(D[j]), D[j])
# pairs compatible under (2,2,1)
for j,jp in combinations(range(s),2):
    cnt=0
    for v in D[j]:
        for w in D[jp]:
            if all(rank([H[j],v,H[jp],w,H[i]])==5 for i in range(s) if i not in (j,jp)): cnt+=1
    if cnt: print('pair',j,jp,cnt)
# full binary CSP on level 1: all pairs must be (2,2,1)-compatible
comp={}
for j,jp in combinations(range(s),2):
    for v in D[j]:
        for w in D[jp]:
            comp[(j,v,jp,w)] = all(rank([H[j],v,H[jp],w,H[i]])==5 for i in range(s) if i not in (j,jp))
best=[0]
def bt(j,assign):
    best[0]=max(best[0],j)
    if j==s: return [dict(assign)]
    out=[]
    for v in D[j]:
        if all(comp[(i,assign[i],j,v)] for i in assign):
            assign[j]=v; out+=bt(j+1,assign); del assign[j]
    return out
sols=bt(0,{})
print('level-1 solutions:',len(sols),'deepest chain reached:',best[0])
