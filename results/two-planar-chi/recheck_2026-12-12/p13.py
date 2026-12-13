import itertools,json,sys
rot={0:[1,2,3],1:[0,4,5],2:[0,6,7],3:[0,7,8],4:[1,8,9],5:[1,9,6],6:[2,5,10],7:[2,11,3],8:[3,12,4],9:[4,12,10,5],10:[6,9,11],11:[7,10,12],12:[8,11,9]}
# faces: dart (u,v) -> next dart (v, w) where w = successor of u in rot[v]
darts={(u,v) for u in rot for v in rot[u]}
faces=[];seen=set()
for d in sorted(darts):
    if d in seen: continue
    f=[];x=d
    while x not in seen:
        seen.add(x);f.append(x[0]);u,v=x;r=rot[v];w=r[(r.index(u)+1)%len(r)];x=(v,w)
    faces.append(f)
E=len(darts)//2;print("V,E,F",13,E,len(faces),"euler",13-E+len(faces),sorted(len(f) for f in faces))
adj={v:set() for v in rot}
for f in faces:
    for a,b in itertools.combinations(f,2): adj[a].add(b);adj[b].add(a)
m=sum(len(s) for s in adj.values())//2
alpha=max(k for k in range(1,14) if any(all(b not in adj[a] for a,b in itertools.combinations(S,2)) for S in itertools.combinations(range(13),k)))
omega=max(k for k in range(1,14) if any(all(b in adj[a] for a,b in itertools.combinations(S,2)) for S in itertools.combinations(range(13),k)))
# 3-connectivity of P
def conn(rem):
    vs=[v for v in rot if v not in rem];st=[vs[0]];s={vs[0]}
    while st:
        x=st.pop()
        for y in rot[x]:
            if y not in rem and y not in s: s.add(y);st.append(y)
    return len(s)==len(vs)
c3=all(conn(set(p)) for p in itertools.combinations(range(13),2))
col=json.load(open(sys.argv[1]))
print("m",m,"alpha",alpha,"omega",omega,"3conn",c3, "colouring keys", type(col), str(col)[:200])
c={int(k):v for k,v in col['colouring'].items()}
print("proper 7-colouring of F(P13):", all(c[a]!=c[b] for a in adj for b in adj[a]), "colours", len(set(c.values())))
