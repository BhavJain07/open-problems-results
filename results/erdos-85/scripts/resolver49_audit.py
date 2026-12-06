# Third, independent resolver of the n=49 certificate trees (audit). Reads raw records only.
import os, re, json, sys
R='results/cert49'; reps=open('results/mvec_reps.txt').read().split()
used=[json.loads(l) for l in open(sys.argv[1])]
U={(d['m'],d['kind'],frozenset(d['cube'])) for d in used}
need=set(); bad=[]
def cube(s): return frozenset(int(t) for t in s.split())
for m in reps:
    d=f'{R}/{m}'; ver=set(); spl={}; kids={}
    nf=f'{d}/adapt/nodes.txt'; aborted=set()
    if os.path.exists(f'{d}/adapt/nodes_aborted_run1.txt'): aborted=set(open(f'{d}/adapt/nodes_aborted_run1.txt').read().splitlines())
    nid_cube={}
    if os.path.exists(nf):
        for line in open(nf).read().splitlines():
            if line in aborted or line.startswith('DONE') or not line.strip(): continue
            head,c=line.split('|'); t=head.split(); nid=None
            if t[0].isdigit(): nid=int(t[0]); t=t[1:]
            st=t[0]
            if st in ('SAT','NOTVERIFIED'): bad.append((m,line[:60]))
            # accept a leaf only if the checker verdict text is present
            if st=='VERIFIED' and re.search(r'\bVERIFIED\(lrat-stream\)', head): ver.add(cube(c))
            if st=='SPLIT' and re.search(r'coverage=VERIFIED\b', head):
                spl[cube(c)]=True
                if nid is not None: nid_cube.setdefault(nid,[]).append(cube(c))
    cf=f'{d}/adapt/children.txt'
    if os.path.exists(cf):
        for line in open(cf).read().splitlines():
            if '||' in line: p,c=line.split('||'); kids.setdefault(cube(p),set()).add(cube(c))
            elif line.strip():
                p,c=line.split('|'); cc=cube(c)
                ps=[x for x in nid_cube.get(int(p),[]) if x<cc]
                if len(ps)!=1: bad.append((m,'legacy child parent ambiguous')); continue
                kids.setdefault(ps[0],set()).add(cc)
    memo={}
    def res(c,path=()):
        if c in memo: return memo[c]
        if c in path: return False
        r = c in ver or (c in spl and c in kids and all(res(k,path+(c,)) for k in kids[c]))
        memo[c]=r; return r
    def collect(c):
        if c in ver: need.add((m,'VERIFIED',c)); return
        need.add((m,'SPLIT',c))
        for k in kids[c]: collect(k)
    if os.path.exists(f'{d}/leaves.txt'):
        leaves=[cube(' '.join(l.split()[:-1])) for l in open(f'{d}/leaves.txt').read().splitlines()]
        drat={}
        for l in open(f'{d}/results.txt').read().splitlines():
            t=l.split()
            if t[1]=='20' and re.match(r'VERIFIED\(\d+KB\)$',t[3]): drat[int(t[0])]=True
        comp=open(f'{d}/complement.txt').read()
        ok=bool(re.search(r'exit=20 \d+s VERIFIED$',comp.strip())) and all(i in drat or res(leaves[i]) for i in range(len(leaves)))
        need.add((m,'CNCCOVER',frozenset()))
        for i,l in enumerate(leaves):
            if i in drat: need.add((m,'CNCLEAF',l))
            else: collect(l)
    else:
        ok=res(frozenset())
        if ok: collect(frozenset())
    if not ok: bad.append((m,'NOT CERTIFIED'))
from collections import Counter
print('resolver3: problems', bad[:5], len(bad))
print('required records', len(need), Counter(k for _,k,_ in need))
print('stats49 used list', len(U), 'equal sets:', need==U, 'missing from used:', len(need-U), 'extra in used:', len(U-need))
