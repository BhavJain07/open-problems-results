#!/usr/bin/env python3
# usage: model2graph.py n solver_output > graph.txt  (vars 1..C(n,2) in order (0,1),(0,2),...)
import sys
n=int(sys.argv[1]); true=set()
for line in open(sys.argv[2]):
    if line.startswith('v'):
        for t in line.split()[1:]:
            v=int(t)
            if v>0: true.add(v)
print('n',n); idx=1
for i in range(n):
    for j in range(i+1,n):
        if idx in true: print(i,j)
        idx+=1
