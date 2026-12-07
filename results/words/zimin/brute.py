import sys, itertools
def z2(X):
    return any(X[:c]==X[-c:] and len(X)>=2*c+1 for c in range(1,len(X)))
def z3inst(s):
    return any(s[:a]==s[-a:] and len(s)>=2*a+1 and z2(s[:a]) for a in range(1,len(s)))
def enc(w):
    return any(z3inst(w[i:j]) for i in range(len(w)) for j in range(i+1,len(w)+1))
# count normalized binary avoiders total, by BFS
def ext(k,maxn):
    tot=0; lvl=[""]
    best=0
    while lvl:
        tot+=len(lvl); nl=[]
        for w in lvl:
            m=max([int(c) for c in w],default=-1)
            for c in range(min(k,m+2)):
                v=w+str(c)
                if not any(z3inst(v[i:]) for i in range(len(v))): nl.append(v)
        if nl: best=len(nl[0])
        lvl=nl
    return tot,best
print(ext(2,100))
