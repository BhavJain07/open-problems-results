"""Independent brute-force semantics vs the CNF encodings (gendirect/pairs2cnf).
Does NOT import common.py. For S=3 (all protocols, K=2,3) and S=4,5 (random + mutated known
solutions) checks: protocol solves the puzzle  <=>  its one-hot assignment satisfies the CNF.
usage: validate_encoding.py"""
import itertools, random, subprocess, sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(HERE,'..','work')

def solves(S, p):
    # p: dict (x, L, R) -> symbol, L/R None at an end. Direct reading of the paper's rule.
    perms=list(itertools.permutations(range(S)))
    def lv(row,x):
        i=row.index(x); return (x, row[i-1] if i>0 else None, row[i+1] if i<S-1 else None)
    ms={row: sorted(p[lv(row,x)] for x in range(S)) for row in perms}
    for a in perms:
        for b in perms:
            if a!=b and ms[a]==ms[b] and any(lv(a,x)==lv(b,x) for x in range(S)):
                return False
    return True

def views(S):
    out=set()
    for row in itertools.permutations(range(S)):
        for i,x in enumerate(row):
            out.add((x, row[i-1] if i>0 else None, row[i+1] if i<S-1 else None))
    key=lambda t:(t[0], -1 if t[1] is None else t[1], -1 if t[2] is None else t[2])
    return sorted(out,key=key)

def load_cnf(path):
    L=open(path).read().split('\n'); cls=[]
    for l in L[1:]:
        t=list(map(int,l.split()))
        if t: cls.append(t[:-1])
    return cls

def sat(cls, K, vs, p):
    true={i*K+p[v]+1 for i,v in enumerate(vs)}
    for c in cls:
        if not any((l in true) if l>0 else (-l not in true) for l in c): return False
    return True

def run(S,K,mode,n=None,seed=0,start=None):
    path=os.path.join(W,f'val_{S}{K}.cnf')
    subprocess.run([sys.executable,os.path.join(HERE,'gendirect.py'),str(S),str(K),path],check=True,stderr=subprocess.DEVNULL)
    cls=load_cnf(path); vs=views(S); rnd=random.Random(seed)
    agree=pos=0; tot=0
    if mode=='all':
        it=(dict(zip(vs,t)) for t in itertools.product(range(K),repeat=len(vs)))
    else:
        def gen():
            base=start
            for i in range(n):
                if base is not None and rnd.random()<0.7:
                    p=dict(base)
                    for _ in range(rnd.randrange(1,3)): p[rnd.choice(vs)]=rnd.randrange(K)
                else:
                    p={v:rnd.randrange(K) for v in vs}
                yield p
                if solves(S,p): base=p
        it=gen()
    for p in it:
        a=solves(S,p); b=sat(cls,K,vs,p); tot+=1; pos+=a
        assert a==b,(S,K,p)
    os.remove(path)
    print(f"S={S} K={K} {mode}: {tot} protocols, {pos} solving, CNF agrees on all")

run(3,1,'all'); run(3,2,'all')
run(4,1,'all')
# Paper's 4R2E protocol (Section 4): A,B,C,D = 0,1,2,3; arrows A->B->C->A, D->everyone.
arrow={(0,1),(1,2),(2,0),(3,0),(3,1),(3,2)}
p42={v:(0 if (v[1] is None or v[2] is None) else int((v[1],v[2]) in arrow)) for v in views(4)}
assert solves(4,p42)
run(4,2,'rand',n=20000,seed=1,start=p42)
import csv
csvp=os.path.join(HERE,'..','dl','paper','ECase_release','sages_anonymous_slips_supplement','data','5R4E_strategy.csv')
p54={}
for r in csv.DictReader(open(csvp)):
    l,rr=int(r['left']),int(r['right'])
    p54[(int(r['sage']),None if l<0 else l,None if rr<0 else rr)]=int(r['symbol'])-1
assert solves(5,p54)
run(5,4,'rand',n=60,seed=2,start=p54)
run(5,3,'rand',n=150,seed=3)
