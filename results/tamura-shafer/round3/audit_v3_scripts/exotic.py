import itertools
# order 5: elements 0,1,2,a=3,b=4 ; aa=ab=1, ba=bb=2
n=5; T=[[0]*n for _ in range(n)]
T[3][3]=T[3][4]=1; T[4][3]=T[4][4]=2
def prod(X,Y,T,n):
    r=0
    for x in range(n):
        if X>>x&1:
            for y in range(n):
                if Y>>y&1: r|=1<<T[x][y]
    return r
q=1<<n
a,b=1<<3,1<<4
pi={a:a|b, a|b:a, b:b}
f={a:1<<1, b:1<<2, a|b:(1<<1)|(1<<2)}
finv={v:k for k,v in f.items()}
Phi={}
for X in range(1,q):
    U=X&(a|b); W=X&7
    if U: Phi[X]=pi[U]|W
    else:
        if W==1: Phi[X]=1
        else: Phi[X]=f[pi[finv[W&6]]]|(W&1)
assert sorted(Phi.values())==list(range(1,q))
bad=sum(1 for X in range(1,q) for Y in range(1,q) if Phi[prod(X,Y,T,n)]!=prod(Phi[X],Phi[Y],T,n))
print('order5 bijective, failures:',bad,'products checked',(q-1)**2, 'Phi{a}=',bin(Phi[a]),'Phi{1}=',bin(Phi[2]))
# order 6 commutative: 0,1,2,3,a=4,b=5: aa=1, ab=ba=3, bb=2
n=6; T=[[0]*n for _ in range(n)]
T[4][4]=1; T[4][5]=T[5][4]=3; T[5][5]=2
q=1<<n; a,b=1<<4,1<<5
pi={a:a|b,a|b:a,b:b}
# colour map h on subsets of {1,2,3} induced by pi
h={}; ok=True
for U in (a,b,a|b):
    for V in (a,b,a|b):
        c=prod(U,V,T,n); d=prod(pi[U],pi[V],T,n)
        if h.get(c,d)!=d: ok=False
        h[c]=d
print('order6 colour map well-defined:',ok,{bin(k):bin(v) for k,v in h.items()})
# extend h to a bijection of nonempty subsets of {1,2,3} (bits 1..3), then Phi
cols=[1<<1,1<<2,1<<3,(1<<1)|(1<<2),(1<<1)|(1<<3),(1<<2)|(1<<3),14]
rest=[c for c in cols if c not in h]; img=[c for c in cols if c not in h.values()]
for perm in itertools.permutations(img):
    hh=dict(h); hh.update(zip(rest,perm))
    Phi={}
    for X in range(1,q):
        U=X&(a|b); W=X&15
        if U: Phi[X]=pi[U]|W
        elif W==1: Phi[X]=1
        else: Phi[X]=hh[W&14]|(W&1)
    if sorted(Phi.values())!=list(range(1,q)): continue
    bad=sum(1 for X in range(1,q) for Y in range(1,q) if Phi[prod(X,Y,T,n)]!=prod(Phi[X],Phi[Y],T,n))
    print('order6 automorphism failures:',bad,'Phi{a}=',bin(Phi[a]),'Phi{1}=',bin(Phi[2])); break
