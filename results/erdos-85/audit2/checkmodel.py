import sys, itertools
n=int(sys.argv[2]); out=sys.argv[1]
lits=set()
for l in open(out):
    if l.startswith('v'): lits|={int(t) for t in l.split()[1:] if int(t)>0}
if not lits: print(out,'no model'); sys.exit()
v=1; adj={i:set() for i in range(n)}
for i in range(n):
    for j in range(i+1,n):
        if v in lits: adj[i].add(j); adj[j].add(i)
        v+=1
deg=sorted(set(len(adj[i]) for i in range(n)))
bad=[(a,b) for a,b in itertools.combinations(range(n),2) if len(adj[a]&adj[b])>1]
tri=sorted(set(sum(1 for y,z in itertools.combinations(adj[w],2) if z in adj[y]) for w in range(n)))
print(out,'degrees',deg,'C4-violating pairs',len(bad),'all in H' if bad and all(min(p)>=8 for p in bad) else '','triangles/vertex',tri)
if not bad: print('edges:',sorted((i,j) for i in range(n) for j in adj[i] if i<j))
