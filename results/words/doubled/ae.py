# classical avoidability exponent test for doubled patterns: AE(p) > beta  iff  no x>=0, sum x=1 with
# x_X <= (beta-1) * (x_X + |u|)  i.e.  (2-beta) x_X - (beta-1) sum_{Y in u} x_Y <= 0  for every pair of consecutive occurrences X u X.
from fractions import Fraction as Fr
from lp import feasible
def gaps(p):
    last={}; G=[]
    for i,c in enumerate(p):
        if c in last: G.append((c,p[last[c]+1:i]))
        last[c]=i
    return G
def ae_greater(p,beta):
    vs=sorted(set(p)); idx={c:i for i,c in enumerate(vs)}; n=len(vs)
    A=[];b=[]
    for X,u in gaps(p):
        r=[Fr(0)]*n; r[idx[X]]+= (2-beta)
        for Y in u: r[idx[Y]]-= (beta-1)
        A.append(r); b.append(0)
    return not feasible(A,b,n)
def ae(p,iters=40):
    lo,hi=Fr(1),Fr(2)
    for _ in range(iters):
        mid=(lo+hi)/2
        if ae_greater(p,mid): lo=mid
        else: hi=mid
    return float(lo)
if __name__=="__main__":
    for p in ["ABACBDCD","ABACDBDC","ABCADBDC","ABCBDADC","ABACBDCEDE","ABACDBCEDE"]:
        print(p, round(ae(p),6))
