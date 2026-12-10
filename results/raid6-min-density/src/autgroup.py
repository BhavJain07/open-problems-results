#!/usr/bin/env python3
"""For each code class in a file: size of its automorphism group under simultaneous conjugation,
and cycle types of the automorphisms (brute force over w!)."""
import re, sys, itertools
from collections import Counter
sys.path.insert(0, __import__('os').path.dirname(__file__))
from brute_canon import load, canon
def cyctype(p):
    seen=set(); t=[]
    for i in range(len(p)):
        if i in seen: continue
        n=0; j=i
        while j not in seen: seen.add(j); j=p[j]; n+=1
        t.append(n)
    return tuple(sorted(t,reverse=True))
seen=set(); stats=Counter()
for w,ms in load(sys.argv[1]):
    c=canon(w,ms)
    if c in seen: continue
    seen.add(c)
    S=set(ms); auts=[]
    for phi in itertools.permutations(range(w)):
        T=set()
        for p,r,cc in ms:
            q=[0]*w
            for a in range(w): q[phi[a]]=phi[p[a]]
            T.add((tuple(q),phi[r],phi[cc]))
        if T==S: auts.append(cyctype(phi))
    stats[(len(auts),tuple(sorted(Counter(auts).items())))]+=1
for k,v in sorted(stats.items()): print(v,"classes with |Aut|=",k[0],"cycle types",k[1])
