from sympy import jacobi_symbol
import sys
def eps_seq(h,k):
    xs=[k,h]; es=[]
    while xs[-1]!=1:
        a,b=xs[-2],xs[-1]
        q,r=divmod(a,2*b)
        if r>b: r=2*b-r; e=-1
        else: e=1
        es.append(e); xs.append(r)
    return es,xs
for k in [13,29,31,37,101]:
    from collections import Counter
    C=Counter()
    for h in range(2,k,2):
        es,xs=eps_seq(h,k)
        # delta_i for i=0..L-1: prod_{l<=i}(-eps_l), L=len(es)
        L=len(es)
        P=1
        for e in es[:L-1]: P*=-e
        C[(P, jacobi_symbol(h,k), L%4)]+=1
    print(k,dict(C))
