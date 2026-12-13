# Rigorous O(1/P) bounds from strips (armchair transfer along x, rows stacked in y).
# lower: rows y = 0 mod P are all '+', blocks of P-1 free rows between  -> s >= ln rho_cc(P)/(2P)
# upper: blocks of P rows, constraints of sites whose vertical partner lies outside the block dropped
#        -> s <= ln rho_free(P)/(2P)
# rho bounded by Collatz-Wielandt with a float Perron approximation; directed error margins.
import numpy as np, sys, mpmath as mp
from xgate import gate
G=gate()
def single(kind):
    g=np.zeros((4,4))
    for s in (0,1):
        for a in (0,1):
            if kind=='free': c=2
            elif kind=='relax': c=a+1    # partner outside: assume it agrees (necessary condition = row validity)
            else: c=a+int(s==1)     # partner is fixed '+'(=1)
            if c==0: continue
            g[2*s+1,2*s+a]=1
            if c==2: g[2*(1-s),2*s+a]=1
    return g
def layer_ops(m,par,mode):
    # local rows 0..m-1 ; global row = local+off
    off=1 if mode=='cc' else 0
    ops=[]; y=0
    glob=lambda l:l+off
    l=0
    while l<m:
        gy=glob(l)
        if gy%2==par:          # pairs (gy,gy+1)
            if l+1<m: ops.append(('pair',l)); l+=2; continue
            ops.append(('one',l,'plus' if mode=='cc' else ('relax' if mode=='relax' else 'free'))); l+=1; continue
        else:                  # partner is gy-1, outside block (only possible for l==0)
            ops.append(('one',l,'plus' if mode=='cc' else ('relax' if mode=='relax' else 'free'))); l+=1; continue
    return ops
def apply(v,m,ops):
    T=v.reshape((4,)*m)
    for op in ops:
        if op[0]=='pair':
            l=op[1]; T=np.tensordot(G,T,axes=([2,3],[l,l+1])); T=np.moveaxis(T,(0,1),(l,l+1))
        else:
            l=op[1]; T=np.tensordot(single(op[2]),T,axes=([1],[l])); T=np.moveaxis(T,0,l)
    return T.reshape(-1)
def bounds(P,mode):
    m=P-1 if mode=='cc' else P
    L0=layer_ops(m,0,mode); L1=layer_ops(m,1,mode)
    mv=lambda v: apply(apply(v,m,L1),m,L0)
    x=np.ones(4**m)
    for it in range(3000):
        y=mv(x); nr=y.max(); y/=nr
        if it>20 and np.abs(y-x).max()<1e-13: x=y;break
        x=y
    xl=np.where(x>1e-12*x.max(),x,0.0)   # nonneg test vector for the lower bound
    yl=mv(xl); pos=xl>0; rmin=(yl[pos]/xl[pos]).min()
    x=x+1e-6*x.max()            # strictly positive test vector for the upper bound
    y=mv(x); r=y/x
    eps=1e-9                     # generous float-rounding margin (sums of nonneg terms)
    return mp.mpf(rmin)*(1-eps), mp.mpf(r.max())*(1+eps), it
if __name__=="__main__":
    mode=sys.argv[1]
    for P in range(int(sys.argv[2]),int(sys.argv[3])+1,2):
        lo,hi,it=bounds(P,mode)
        b= (mp.log(lo)/(2*P)) if mode=='cc' else (mp.log(hi)/(2*P))
        print(mode,P,"rho in [%s,%s]"%(mp.nstr(lo,17),mp.nstr(hi,17)),"bound s %s %s"%('>=' if mode=='cc' else '<=',mp.nstr(b,12)),it,flush=True)
