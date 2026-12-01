#!/usr/bin/env python3
"""print basic invariants of trees: diameter, degree sequence, #leaves, core size."""
import sys
def info(k, edges):
    adj=[[] for _ in range(k)]
    for a,b in edges: adj[a].append(b); adj[b].append(a)
    def bfs(s):
        d=[-1]*k; d[s]=0; q=[s]
        for v in q:
            for w in adj[v]:
                if d[w]<0: d[w]=d[v]+1; q.append(w)
        return d
    diam=max(max(bfs(v)) for v in range(k))
    leaves=sum(1 for v in range(k) if len(adj[v])==1)
    degs=sorted((len(a) for a in adj), reverse=True)
    # caterpillar: removing leaves gives a path
    core=[v for v in range(k) if len(adj[v])>1]
    cs=set(core)
    cat=all(sum(1 for w in adj[v] if w in cs)<=2 for v in core)
    spider=sum(1 for d in degs if d>=3)<=1
    return diam, leaves, degs, cat, spider
if __name__=='__main__':
    for line in open(sys.argv[1]):
        p=line.split(); i=p[0]; e=[tuple(map(int,x.split('-'))) for x in p[1:]]
        d,l,degs,cat,sp=info(len(e)+1,e)
        print(i,'diam=%d leaves=%d cat=%d spider=%d degs=%s'%(d,l,cat,sp,''.join(map(str,degs))))
