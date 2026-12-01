# Float exploration of the branch-and-bound proof tree (not rigorous; for sizing).
import sys, itertools, numpy as np
from scipy.optimize import linprog
from math import comb
m=int(sys.argv[1]); PMAX=float(sys.argv[2]) if len(sys.argv)>2 else 1/3
N=1<<m
subs=[s for s in range(1,N)]
def elems(s): return [i for i in range(m) if s>>i&1]
def dominates(t,s):  # w(t)>=w(s) for all sorted-decreasing w
    a=elems(s); b=elems(t)
    if len(b)<len(a): return False
    return all(b[i]<=a[i] for i in range(len(a)))
up=[[t for t in subs if dominates(t,s)] for s in range(N)]
down=[[t for t in subs if dominates(s,t)] for s in range(N)]
order=sorted(subs,key=lambda s:(bin(s).count('1'),sum(elems(s))))
order=[s for s in order if s!=1]
# base constraints A x <= b, x=(w_0..w_{m-1},p)
def row(s,sign):  # sign=+1: w(s)-p>=0 -> -(w(s)-p)<=0 ; sign=-1: w(s)-p<=0
    r=np.zeros(m+1)
    for i in elems(s): r[i]=1
    r[m]=-1
    return (-r if sign>0 else r)
baseA=[];baseb=[]
for i in range(m-1):
    r=np.zeros(m+1); r[i+1]=1; r[i]=-1; baseA.append(r); baseb.append(0)
r=np.zeros(m+1); r[m]=1; baseA.append(r); baseb.append(PMAX)
baseA.append(row(1,-1)); baseb.append(0)
Aeq=np.zeros((1,m+1)); Aeq[0,:m]=1
bounds=[(0,1)]*(m+1)
def prange(A,b):
    A=np.array(baseA+A); b=np.array(baseb+b)
    c=np.zeros(m+1); c[m]=1
    r1=linprog(c,A_ub=A,b_ub=b,A_eq=Aeq,b_eq=[1],bounds=bounds,method='highs')
    if r1.status!=0: return None
    r2=linprog(-c,A_ub=A,b_ub=b,A_eq=Aeq,b_eq=[1],bounds=bounds,method='highs')
    return r1.fun,-r2.fun
def poly_ok(I,a,b):
    # I = set of in-subsets (already up-closed). measure poly coefficients by size
    cnt=[0]*(m+1)
    for s in I: cnt[bin(s).count('1')]+=1
    ps=np.linspace(a,b,200)
    g=sum(cnt[k]*ps**k*(1-ps)**(m-k) for k in range(m+1))-ps
    return g.min()
nodes=0; bad=[]
def dfs(state,A,b):
    global nodes
    nodes+=1
    pr=prange(A,b)
    if pr is None: return
    a,bb=pr
    if a> bb+1e-12: return
    if a>1/3-1e-12: return  # p=1/3 handled by AEFT
    I=[s for s in subs if state[s]==1]
    if poly_ok(I,a,bb)>1e-9: return
    und=[s for s in order if state[s]==0]
    if not und:
        bad.append((a,bb,poly_ok(I,a,bb),sorted(I))); return
    s=und[0]
    # branch in
    st=state.copy(); 
    for t in up[s]: st[t]=1
    dfs(st,A+[row(s,1)],b+[0])
    st=state.copy()
    for t in down[s]:
        if st[t]==0: st[t]=-1
    st[s]=-1
    dfs(st,A+[row(s,-1)],b+[0])
state=[0]*N
for t in down[1]: state[t]=-1   # {1} out
state[1]=-1
dfs(state,[],[])
print("m",m,"nodes",nodes,"bad leaves",len(bad))
for x in bad[:10]: print(x[:3])
