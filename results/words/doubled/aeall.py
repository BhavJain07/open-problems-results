import sys
from canon import rcanon
from ae import ae
pats=set()
for fn in sys.argv[1:]:
    for line in open(fn):
        w=line.split()[0]; pats.add(rcanon(w))
res=sorted((ae(p,30),p) for p in pats)
for a,p in res: print("%.5f %s"%(a,p))
