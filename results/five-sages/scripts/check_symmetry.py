# Verify that every element of S5 x Z2 x S3 is a symmetry of the direct CNF.  The CNF consists of
# one-hot clauses per view plus, for each pair constraint (da,db), all clauses forbidding equal
# multisets; that clause family is invariant under symbol permutations and is determined by the
# unordered pair {da,db} of view sets.  So it suffices that the view action maps the set of
# pair constraints onto itself; we check exactly that, and spot-check whole-clause invariance.
import itertools, random
from common import *
K=3; vs=all_views(5); vi={v:i for i,v in enumerate(vs)}
P=[l for l in open('../work/pairs5.txt').read().split('\n')[1:] if l]
pairs=set()
for l in P:
    t=list(map(int,l.split())); n=t[0]
    pairs.add(frozenset([frozenset(t[1:1+n]),frozenset(t[1+n:])]))
def act(v,pi,rev):
    x,Lf,R=v; m=lambda a: None if a is None else pi[a]
    if rev: Lf,R=R,Lf
    return (m(x),m(Lf),m(R))
cnt=0
for pi in itertools.permutations(range(5)):
    for rev in (0,1):
        g={i:vi[act(v,pi,rev)] for i,v in enumerate(vs)}
        img={frozenset(frozenset(g[i] for i in side) for side in pr) for pr in pairs}
        assert img==pairs; cnt+=1
print(cnt,'view symmetries map the',len(pairs),'pair constraints onto themselves (x6 symbol perms)')
L=open('../work/d53.cnf').read().split('\n')
cls={frozenset(map(int,l.split()[:-1])) for l in L[1:] if l.strip()}
rnd=random.Random(0)
for _ in range(5):
    pi=list(range(5)); rnd.shuffle(pi); rev=rnd.randrange(2); tau=list(range(3)); rnd.shuffle(tau)
    mp={vi[v]*K+c+1: vi[act(v,pi,rev)]*K+tau[c]+1 for v in vs for c in range(K)}
    assert {frozenset((mp[abs(l)] if l>0 else -mp[abs(l)]) for l in c) for c in cls}==cls
print('5 random full-group elements verified clause-by-clause on',len(cls),'clauses')
