"""Independent exhaustive checker for a 5-sage row protocol without seat labels (5RnE).
usage: verify_strategy.py strategy.csv     (rows: sage,left,right,symbol; -1 = no neighbour)
Checks: table covers all 100 local views; for every sage and every pair of distinct rows giving
that sage the same local view, the multisets of written symbols differ."""
import sys, csv, itertools
p={}
for r in csv.reader(open(sys.argv[1])):
    if not r or r[0]=='sage': continue
    s,l,rr,c=map(int,r[:4]); p[(s,None if l<0 else l,None if rr<0 else rr)]=c
def lv(row,x):
    i=row.index(x); return (x,row[i-1] if i>0 else None,row[i+1] if i<4 else None)
rows=list(itertools.permutations(range(5)))
need={lv(r,x) for r in rows for x in range(5)}
assert need<=set(p), 'missing views'
ms={r:tuple(sorted(p[lv(r,x)] for x in range(5))) for r in rows}
bad=[(x,a,b) for x in range(5) for a,b in itertools.combinations(rows,2) if lv(a,x)==lv(b,x) and ms[a]==ms[b]]
print('symbols used:',sorted({p[v] for v in need}),'; failures:',len(bad))
print('PROTOCOL SUCCEEDS' if not bad else 'PROTOCOL FAILS')
