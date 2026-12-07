from brute import fib, closed
f=fib(3000)
def border(u):
    for b in range(len(u)-1,0,-1):
        if u[:b]==u[-b:]: return b
    return 0
def profile(w,key):
    n=len(w); S={w[i:j] for i in range(n) for j in range(i+1,n+1)}
    cnt={}
    for u in S:
        if closed(u):
            k=key(u); cnt[k]=cnt.get(k,0)+1
    return cnt
for keyname,key in [("len",len),("border",lambda u: border(u) if len(u)>1 else -len(u))]:
    fails=[]
    for n in range(2,60):
        facs={}
        for i in range(400):
            w=f[i:i+n]
            if w not in facs: facs[w]=i
        profs={w:profile(w,key) for w in facs}
        tot={w:sum(p.values()) for w,p in profs.items()}
        mn=min(tot.values()); mins=[w for w in profs if tot[w]==mn]
        keys=set(k for p in profs.values() for k in p)
        ok=False
        for wm in mins:
            if all(profs[wm].get(k,0)<=min(p.get(k,0) for p in profs.values()) for k in keys): ok=True
        if not ok: fails.append(n)
    print(keyname, "termwise-min fails at n:", fails)
