"""Glue: emit graph6 for structured families (circulants n<=MAXN, dihedral Cayley graphs,
Kneser graphs, line graphs of small connected graphs are handled separately)."""
import sys
from itertools import combinations
def g6(n, E):
    bits=[]
    for j in range(1,n):
        for i in range(j):
            bits.append(1 if (i,j) in E or (j,i) in E else 0)
    while len(bits)%6: bits.append(0)
    return chr(n+63)+''.join(chr(63+int(''.join(map(str,bits[k:k+6])),2)) for k in range(0,len(bits),6))
fam=sys.argv[1]; N=int(sys.argv[2])
if fam=='circ':
    for n in range(5,N+1):
        half=list(range(1,n//2+1)); seen=set()
        for r in range(1,len(half)+1):
            for C in combinations(half,r):
                # canonical up to multipliers coprime to n
                from math import gcd
                key=min(tuple(sorted(min((a*c)%n,n-(a*c)%n) for c in C)) for a in range(1,n) if gcd(a,n)==1)
                if key in seen: continue
                seen.add(key)
                E={(i,(i+c)%n) for i in range(n) for c in C if (i+c)%n!=i}
                print(g6(n,E))
elif fam=='dihedral':
    # Cayley graphs of D_m (order 2m), generators: rotations r^a (a in A) and reflections s r^b (b in B)
    for m in range(3,N//2+1):
        n=2*m; rots=list(range(1,m//2+1))
        for ra in range(0,len(rots)+1):
            for A in combinations(rots,ra):
                for rb in range(1,4):
                    for B in combinations(range(m),rb):
                        if 0 not in B: continue
                        E=set()
                        for x in range(n):
                            f,k=divmod(x,m)   # element s^f r^k
                            for a in A:
                                for sg in (a,-a):
                                    # right mult by r^sg
                                    y=f*m+(k+sg)%m; E.add((min(x,y),max(x,y)))
                            for b in B:
                                # (s^f r^k)(s r^b) = s^{f+1} r^{-k+b}
                                y=((f+1)%2)*m+(b-k)%m; E.add((min(x,y),max(x,y)))
                        E={e for e in E if e[0]!=e[1]}
                        print(g6(n,E))
elif fam=='kneser':
    for nn in range(5,N+1):
        for k in range(1,(nn-1)//2+1):
            V=list(combinations(range(nn),k))
            if len(V)>32: continue
            E={(i,j) for i in range(len(V)) for j in range(i+1,len(V)) if not set(V[i])&set(V[j])}
            print(g6(len(V),E))
