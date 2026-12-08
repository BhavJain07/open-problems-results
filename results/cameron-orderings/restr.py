import sys
from collections import Counter
q=int(sys.argv[1]); n=int(sys.argv[2])
types=[tuple(map(int,l.split())) for l in open(f'reps/q{q}n{n}.txt')]
M=q**(n-1)
r=Counter(tuple(x for x in t if x<M) for t in types)
print(len(types),'types ->',len(r),'distinct restrictions; multiplicities',Counter(r.values()))
