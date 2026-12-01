#!/usr/bin/env python3
"""Independent checker: reads a graph (edge list 'a b' per line, first line 'n N') or a
SAT model + n, and checks C4-freeness (every pair has <=1 common neighbour) and min degree."""
import sys, itertools
def load_edges(fn):
    n=None; E=[]
    for line in open(fn):
        p=line.split()
        if not p or p[0].startswith('#'): continue
        if p[0]=='n': n=int(p[1]); continue
        E.append((int(p[0]),int(p[1])))
    return n,E
def check(n,E):
    adj=[set() for _ in range(n)]
    for a,b in E:
        assert a!=b and 0<=a<n and 0<=b<n
        adj[a].add(b); adj[b].add(a)
    for a,b in itertools.combinations(range(n),2):
        if len(adj[a]&adj[b])>1: return False,'C4 through %d,%d'%(a,b)
    degs=[len(s) for s in adj]
    return True,'C4-free, n=%d, edges=%d, min degree=%d, max degree=%d'%(n,sum(degs)//2,min(degs),max(degs))
if __name__=='__main__':
    n,E=load_edges(sys.argv[1]); ok,msg=check(n,E); print('OK' if ok else 'FAIL', msg); sys.exit(0 if ok else 1)
