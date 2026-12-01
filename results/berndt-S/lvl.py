import sys, math
sys.setrecursionlimit(10000)
def Shk(h,k):
    sign=1; acc=0
    while True:
        if k==1: return acc
        h%=2*k
        if h>k: h=2*k-h; sign=-sign
        if (h&1) and (k&1): return acc
        acc+=sign; sign=-sign; h,k=k,h
for k in [int(x) for x in sys.argv[1:]]:
    M1=0; R=0; Rabs=0; tot=(k-1)//2
    for n in range(2,k,2):
        c=k%(2*n); e=c-n
        E=abs(e); sg=1 if e>0 else -1
        q=(n-1)//E; g=n-E*q
        w2=Shk(E+g,g) if g>0 else 0
        W=Shk(n-E,n)
        assert W==q-w2,(n,E,W,q,w2)
        M1+=sg*q; R-=sg*w2; Rabs+=abs(w2)
    S=tot+M1+R
    print(k,S,round(M1/k,3),round(R/k,3),round(Rabs/k,3), round(0.5*math.log(k),3))
