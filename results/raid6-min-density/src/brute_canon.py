#!/usr/bin/env python3
"""Brute-force canonical form under ALL w! simultaneous conjugations (no structural lemma used).
Usage: brute_canon.py file1 [file2 ...]  -> prints number of distinct classes per file and of the union."""
import re, sys, itertools
def load(fn):
    out=[]
    for l in open(fn):
        if not l.startswith('CODE'): continue
        w=int(re.search(r"w=(\d+)",l).group(1))
        ms=[(tuple(map(int,p.split(','))),int(r),int(c)) for p,r,c in re.findall(r"\[([\d,]+);(\d+),(\d+)\]",l)]
        out.append((w,ms))
    return out
def canon(w,ms):
    best=None
    for phi in itertools.permutations(range(w)):
        enc=[]
        for p,r,c in ms:
            q=[0]*w
            for a in range(w): q[phi[a]]=phi[p[a]]
            enc.append((tuple(q),phi[r],phi[c]))
        enc=tuple(sorted(enc))
        if best is None or enc<best: best=enc
    return best
if __name__ != "__main__":
    pass
else:
  allc={}
  for fn in sys.argv[1:]:
      cs=set(canon(w,ms) for w,ms in load(fn))
      allc[fn]=cs
      print(fn, "classes:", len(cs))
  u=set().union(*allc.values())
  print("union classes:", len(u))
