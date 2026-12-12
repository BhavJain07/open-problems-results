import random, sys
from itertools import permutations
from stv import stv
from rcv import show_ballot
N='ABCDE'
def run(m1, m2, n, S, trials, seed=11, maxm=9, need_full=True):
    rng=random.Random(seed)
    U=[tuple((c,) for c in p) for k in (1,2,3) for p in permutations(range(n),k)]
    best=None
    for _ in range(trials):
        k=rng.randint(2,5)
        prof=tuple((rng.randint(1,maxm),b) for b in rng.sample(U,k))
        a=stv(prof,range(n),S,m1); b=stv(prof,range(n),S,m2)
        if len(a)==1 and len(b)==1 and a!=b:
            if need_full and any('UNDERFILL' in s for s in a|b): continue
            tot=sum(x for x,_ in prof)
            if best is None or tot<best[0]: best=(tot,prof,a,b)
    return best
if __name__=='__main__':
    m1,m2,n,S,tr=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
    nf = '--allow-underfill' not in sys.argv
    b=run(m1,m2,n,S,tr,need_full=nf)
    if not b: print('none'); sys.exit()
    tot,prof,a,bb=b
    print(m1,'vs',m2,'total',tot)
    for m,x in prof: print(f'  {m} x {show_ballot(x,N)}')
    print(' ',m1,[sorted(str(N[c]) if c!='UNDERFILL' else c for c in s) for s in a])
    print(' ',m2,[sorted(str(N[c]) if c!='UNDERFILL' else c for c in s) for s in bb])
