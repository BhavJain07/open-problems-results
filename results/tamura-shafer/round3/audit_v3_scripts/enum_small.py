import itertools, sys
sys.path.insert(0,'/tmp/ts_audit')
import mycert as m
def classes(a,s):
    perms=list(itertools.permutations(range(a)))
    vperms=[(0,)+p for p in itertools.permutations(range(1,s))]
    seen=set(); reps=[]
    for vals in itertools.product(range(s),repeat=a*a):
        if set(range(1,s))-set(vals): continue
        c=[vals[i*a:(i+1)*a] for i in range(a)]
        if any(all(c[x][y]==0 for y in range(a)) and all(c[y][x]==0 for y in range(a)) for x in range(a)): continue
        key=min(tuple(t[c[p.index(x)][p.index(y)]] for x in range(a) for y in range(a)) for p in perms for t in vperms)
        if key in seen: continue
        seen.add(key); reps.append(c)
    return reps
def table(c,a,s,n):
    T=[[a]*n for _ in range(n)]
    for x in range(a):
        for y in range(a):
            if c[x][y]: T[x][y]=a+c[x][y]
    return T
def mono(T):
    n=len(T); z=T[T[0][0]][0]
    for x in range(n):
        if len({T[x][y] for y in range(n)}-{z})>1 or len({T[y][x] for y in range(n)}-{z})>1: return False
    return True
for n in (4,5,6):
    tot=1; cnt={'TWIN':1}; mon=1   # null semigroup
    for s in range(2,n):
        for a in range(1,n-s+1):
            if s-1>a*a: continue
            for c in classes(a,s):
                T=table(c,a,s,n); tot+=1; mon+=mono(T)
                r,_=m.certify(T); cnt[r]=cnt.get(r,0)+1
    print('n',n,'3-nil incl null',tot,'mono',mon,cnt)
