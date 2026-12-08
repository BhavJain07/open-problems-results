"""Construct the conjectured families of compatible orders and compare their
GL-orbit canonical forms with the exhaustive enumeration in reps/."""
import sys, itertools
q=int(sys.argv[1]); n=int(sys.argv[2])
N=q**n
inv={a:b for a in range(1,q) for b in range(1,q) if a*b%q==1}
def vec(x): return [(x//q**i)%q for i in range(n)]
def enc(v): return sum((c%q)*q**i for i,c in enumerate(v))
V=[vec(x) for x in range(N)]
def lead(v):
    k=max(i for i in range(n) if v[i]); return k, v[k]
def canon(order):
    """order: list of ints (all vectors).  Return canonical sequence: express in greedy basis."""
    # greedy basis
    basis=[]; spanset={0}
    for x in order:
        if x not in spanset:
            basis.append(V[x])
            new=set()
            for s in spanset:
                for c in range(q):
                    new.add(enc([a+c*b for a,b in zip(V[s],V[x])]))
            spanset=new
    # coordinates: map sum c_i basis_i -> sum c_i q^i
    coord={}
    for cs in itertools.product(range(q),repeat=n):
        v=[0]*n
        for c,b in zip(cs,basis):
            v=[a+c*bb for a,bb in zip(v,b)]
        coord[enc(v)]=enc(list(cs))
    return tuple(coord[x] for x in order)
perms=list(itertools.permutations(range(q)))
units=list(range(1,q))
def rk(p,a): return p.index(a)
res={}
def add(name,keyf,zero_slots):
    nz=sorted(range(1,N),key=lambda x:keyf(V[x]))
    for slot in zero_slots(nz):
        o=nz[:slot]+[0]+nz[slot:]
        c=canon(o)
        res.setdefault(c,set()).add(name)
mus=list(itertools.permutations(units))
for mu in mus:
    m=lambda l: mu.index(l)
    # F1: (eps*k, lambda, lower lex with prec_lambda)
    for eps in (1,-1):
        for precs in itertools.product(perms,repeat=q-1):
            P=dict(zip(units,precs))
            def key(v,eps=eps,P=P,m=m):
                k,l=lead(v); return (eps*k, m(l))+tuple(rk(P[l],v[j]) for j in range(k-1,-1,-1))
            add('F1',key,lambda nz:[0,len(nz)])
    # F2: (lambda, eps_l*k, lower lex prec_l)
    for epss in itertools.product((1,-1),repeat=q-1):
        for precs in itertools.product(perms,repeat=q-1):
            P=dict(zip(units,precs)); E=dict(zip(units,epss))
            def key(v,P=P,E=E,m=m):
                k,l=lead(v); return (m(l), E[l]*k)+tuple(rk(P[l],v[j]) for j in range(k-1,-1,-1))
            per=(N-1)//(q-1)
            add('F2',key,lambda nz:[i*per for i in range(q)])
    # F3: (eps*k, normalized lower lex prec, lambda)
    for eps in (1,-1):
        for prec in perms:
            def key(v,eps=eps,prec=prec,m=m):
                k,l=lead(v); il=inv[l]
                return (eps*k,)+tuple(rk(prec,v[j]*il%q) for j in range(k-1,-1,-1))+(m(l),)
            add('F3',key,lambda nz:[0,len(nz)])
fams={}
for c,s in res.items(): fams[tuple(sorted(s))]=fams.get(tuple(sorted(s)),0)+1
print('constructed orbits:',len(res),fams)
try:
    reps=set(tuple(map(int,l.split())) for l in open(f'reps/q{q}n{n}.txt'))
    print('enumerated:',len(reps),' constructed subset of enumerated:',set(res)<=reps,' equal:',set(res)==reps)
except FileNotFoundError: pass
