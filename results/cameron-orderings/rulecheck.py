"""Sanity check of the general rule family for q = 4, 5 (and 2, 3):
random parameter choices -> order on F_q^n -> direct compatibility test."""
import sys, random, itertools
q=int(sys.argv[1]); n=int(sys.argv[2]); trials=int(sys.argv[3]); random.seed(int(sys.argv[4]) if len(sys.argv)>4 else 1)
if q==4:
    A=[[a^b for b in range(4)] for a in range(4)]
    lg={1:0,2:1,3:2}; ex=[1,2,3]
    M=[[0 if a==0 or b==0 else ex[(lg[a]+lg[b])%3] for b in range(4)] for a in range(4)]
else:
    A=[[(a+b)%q for b in range(q)] for a in range(q)]; M=[[(a*b)%q for b in range(q)] for a in range(q)]
inv={a:b for a in range(1,q) for b in range(1,q) if M[a][b]==1}
N=q**n
V=[tuple((x//q**i)%q for i in range(n)) for x in range(N)]
enc=lambda v: sum(c*q**i for i,c in enumerate(v))
vadd=lambda u,v: tuple(A[a][b] for a,b in zip(u,v))
vmul=lambda c,v: tuple(M[c][a] for a in v)
def span(gens):
    s={tuple([0]*n)}
    for g in gens: s={vadd(x,vmul(c,g)) for x in s for c in range(q)}
    return frozenset(s)
subs={}
cur={span([])}
for k in range(1,n):
    nxt=set()
    for U in cur:
        for v in V:
            if v not in U: nxt.add(frozenset(vadd(x,vmul(c,v)) for x in U for c in range(q)))
    subs[k]=list(nxt); cur=nxt
def pattern(seq):
    basis=[]; coords={tuple([0]*n):()}; out=[]
    for y in seq:
        if y in coords: c=coords[y]; out.append(c+(0,)*(len(basis)-len(c)))
        else:
            out.append(None); basis.append(y); new={}
            for s,cs in coords.items():
                cs=cs+(0,)*(len(basis)-1-len(cs))
                for a in range(q): new[vadd(s,vmul(a,y))]=cs+(a,)
            coords=new
    return tuple(out)
def compatible(order):
    pos={v:i for i,v in enumerate(order)}
    for k,L in subs.items():
        pats={pattern(sorted(U,key=pos.get)) for U in L}
        if len(pats)!=1: return False
    return True
units=list(range(1,q))
def random_rule():
    u=units[:]; random.shuffle(u)
    # ordered partition into superclasses, each into ordered classes
    def opart(lst):
        parts=[]; 
        for x in lst:
            if parts and random.random()<0.5: parts[-1].append(x)
            else: parts.append([x])
        return parts
    supers=[]
    for S in opart(u):
        classes=[]
        for C in opart(S):
            pr=list(range(q)); random.shuffle(pr)
            mu=C[:]; random.shuffle(mu)
            classes.append((C,pr,mu))
        supers.append((S,random.choice((1,-1)),classes))
    z=random.randrange(len(supers)+1)
    return supers,z
def build(rule):
    supers,z=rule
    info={}
    for si,(S,eps,classes) in enumerate(supers):
        for ci,(C,pr,mu) in enumerate(classes):
            for l in C: info[l]=(si,eps,ci,pr,mu)
    def key(v):
        k=max(i for i in range(n) if v[i]); l=v[k]; si,eps,ci,pr,mu=info[l]; il=inv[l]
        return (si,eps*k,ci)+tuple(pr.index(M[v[j]][il]) for j in range(k-1,-1,-1))+(mu.index(l),)
    nz=sorted((v for v in V if any(v)),key=key)
    cut=sum(1 for v in nz if info[v[max(i for i in range(n) if v[i])]][0]<z)
    return nz[:cut]+[tuple([0]*n)]+nz[cut:]
bad=0
for t in range(trials):
    r=random_rule()
    if not compatible(build(r)): bad+=1; print('NOT compatible:',r)
print(f'q={q} n={n}: {trials} random rule orders tested, {bad} failures')
