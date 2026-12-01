import sys
from collections import defaultdict
def chain(h,k):
    # returns list of (A_i, A_{i-1}, eps_i, x_i, x_{i+1}, delta_i) for i=0..L-1
    xs=[k,h]; qs=[None]; es=[None]
    while xs[-1]!=1:
        a,b=xs[-2],xs[-1]
        q,r=divmod(a,2*b)
        if r>b: q+=1; r=2*b-r; e=-1
        else: e=1
        qs.append(q); es.append(e); xs.append(r)
    L=len(xs)-1
    A=[0,1] # A_{-1}, A_0
    out=[]; delta=1
    for i in range(0,L):
        if i>=1:
            # A_i = 2q_i A_{i-1} + eps_{i-1} A_{i-2}; eps_0 := +1 irrelevant since A_{-1}=0
            Ai = 2*qs[i]*A[-1] + (es[i-1] if i>=2 else 1)*A[-2]
            A.append(Ai)
            delta*= -es[i]
        Ai,Aim1=A[-1],A[-2]
        e_i = es[i+1] if i+1<len(es) else None
        out.append((Ai,Aim1,es[i] if i>=1 else 0,xs[i],xs[i+1],delta))
    return out
k=int(sys.argv[1])
tot=0; recs=[]
for h in range(2,k,2):
    for (A,Ap,e,x,xp,d) in chain(h,k):
        recs.append((A,Ap,e,x,xp,d)); tot+=d
print('S',tot)
bad=0
for (A,Ap,e,x,xp,d) in recs:
    if not (A*x + e*Ap*xp==k):
        bad+=1
print('repr failures',bad, len(recs))
for r in recs[:40]: print(r)
from collections import defaultdict
sig=defaultdict(set); sigx=defaultdict(set)
for (A,Ap,e,x,xp,d) in recs:
    if Ap==0: continue
    sig[(A,Ap)].add(d*e); sigx[(x,xp)].add(d*e)
print('A-consistent', all(len(v)==1 for v in sig.values()), 'x-consistent', all(len(v)==1 for v in sigx.values()))
# test formula: sigma(A,A') vs inverse of A' mod A
cnt=0;tests=defaultdict(int)
for (A,Ap),v in sig.items():
    s=list(v)[0]
    if A>2:
        inv=pow(Ap,-1,A)
        tests[(s, A%2, 'low' if inv< A/2 else 'high')]+=1
print(dict(tests))
from sympy import jacobi_symbol
t2=defaultdict(int)
for (A,Ap),v in sig.items():
    s=list(v)[0]
    if A%2==1: j=jacobi_symbol(Ap,A); key=('Aodd',A%4,Ap%4)
    else: j=jacobi_symbol(A,Ap); key=('Aeven',A%4,Ap%4)
    t2[(key,s*j)]+=1
for kk in sorted(t2): print(kk,t2[kk])
