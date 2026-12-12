#!/usr/bin/env python3
"""mat2edges.py file [edgechar] : 0/1 adjacency matrix rows -> edge list. edgechar default '1'.
If the matrix is dense (more 1s than 0s) use edgechar 0 (complement given)."""
import sys
rows=[l.strip() for l in open(sys.argv[1]) if l.strip()]
ec=sys.argv[2] if len(sys.argv)>2 else '1'
n=len(rows); E=[(i,j) for i in range(n) for j in range(i+1,n) if rows[i][j]==ec]
print(n,len(E))
for e in E: print(*e)
