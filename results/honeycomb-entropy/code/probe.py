import numpy as np, itertools, sys
def rows(W):
    out=[]
    for m in range(1<<W):
        s=[(m>>x)&1 for x in range(W)]
        ok=True; inter=[]
        for x in range(W):
            l=s[x-1]==s[x]; r=s[(x+1)%W]==s[x]
            if not(l or r): ok=False;break
            inter.append(l and r)
        if ok: out.append((s,inter))
    return out
def mat(R,par,W):
    n=len(R); M=np.zeros((n,n))
    for i,(s,a) in enumerate(R):
        for j,(t,b) in enumerate(R):
            M[i,j]=all((a[x] and b[x]) or s[x]==t[x] for x in range(par,W,2))
    return M
for W in [4,6,8,10]:
    R=rows(W); A=mat(R,0,W); B=mat(R,1,W)
    ea=np.linalg.eigvalsh(A); ev=np.linalg.eigvals(A@B)
    lam=max(abs(ev))
    print(W,len(R),"minEig(A)=%.4f"%ea.min(),"S/site=%.6f"%(np.log(lam)/(2*W)),
          "max|Im|=%.2e"%abs(ev.imag).max(),"minRe=%.3f"%ev.real.min())
