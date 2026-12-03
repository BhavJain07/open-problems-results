import sympy as sp
from sympy import Rational as R
x,v,a,k=sp.symbols('x v a k',positive=True)
print("== Appendix (Prop three-quarters), t=41/54, v=1/(x+8) ==")
t=R(41,54); vv=1/(x+8); S=3+2*vv
Q=(S-1)/(S-vv); P=t/S+2*vv/((S-1)*(S-vv)); kap=(1-t)*(3+vv)*(2+vv)
J=lambda x1:(1-vv)*(48/t*(1/t-x1)-24*Q/t+1)+(54*kap-27)*x1-54
for name,e in [("tQ/2-P",t*Q/2-P),("4/9(1-t/2)-P",R(4,9)*(1-t/2)-P),("J(1/2)",J(R(1,2))),("J(7/10)",J(R(7,10)))]:
    n,dn=sp.fraction(sp.together(sp.simplify(e)))
    pn=sp.Poly(sp.expand(n),x); pd=sp.Poly(sp.expand(dn),x)
    sgn=1 if all(c>0 for c in pd.coeffs()) else (-1 if all(c<0 for c in pd.coeffs()) else 0)
    cn=pn.coeffs()
    print(name,"deg",pn.degree(),"num coeffs all same sign:",all(c>0 for c in cn) or all(c<0 for c in cn),
          "sign(num)*sign(den) =", (1 if cn[0]>0 else -1)*sgn)
print("x1<=1/kappa<7/10 for k>=8:", sp.simplify(1/kap.subs(x,0)), float(1/kap.subs(x,0)), "(kappa increasing in v? decreasing as k grows) limit k->oo:", float(1/((1-t)*6)))
print("w>4/9 check q(4/9)>0 at r in (1/3,1/2):", [sp.nsimplify((1+r)*R(16,81)-(2+r+t*(1-r))*R(4,9)+1) for r in (R(1,3),R(1,2))])
print("== countgate n>=4k+2 algebra ==")
r=k/(3*k+2); beta=(16*k+9)/(9*(4*k+1))
rhs=(1+r)/8*(1+4*r+(8-9*r)*beta)
claim=R(41,54)-(21*k**2-127*k-79)/(54*(4*k+1)*(3*k+2)**2)
print("rhs==claim:",sp.simplify(rhs-claim)==0)
print("== boundary-ratio ==")
kk=sp.symbols('kk',integer=True,positive=True)
print(sp.simplify(R(7,8)*sp.binomial(3*kk-2,kk)/sp.binomial(3*kk,kk-1)-7*(8*kk**2-2)/(24*kk*(3*kk-1))).rewrite(sp.factorial).simplify())
print(sp.factor(sp.simplify(7*(8*k**2-2)/(24*k*(3*k-1))-R(41,54)-R(5,24)/k)))
print("== small-k equality constants ==")
from math import comb
from fractions import Fraction as Fr
for kv,n in [(4,17),(5,21),(6,25)]:
    Bk=Fr(6,5)*(Fr(comb(3*kv-2,kv),comb(3*kv,kv-1))-Fr(7,18))
    th=Fr((kv-1)*(n-kv-1),(n-2)*(n-3)); p=Fr(kv,n); rr=Fr(kv,n-kv); Qn=Fr(n-kv,n-1); vk=Fr(1,kv)
    u=lambda H:(p+rr/((n-1)*H))/(1-H)
    V=lambda x1: Fr(3,25)*(432*th**3-Qn**3)+(x1+Fr(10,9)*(1-4*Bk*x1))/(1-vk)
    lowb=Qn*(1/u(Fr(5,13))-1); u7=u(Fr(7,25))
    print(kv,n,"B_k=",Bk,"theta=",th,"V(7/25)<lowb:",V(Fr(7,25))<lowb,"u(7/25)<1/2:",u7<Fr(1,2),
          "Q(1-3u+3u^2)>3th u:",Qn*(1-3*u7+3*u7**2)>3*th*u7, "40B/9>1:",40*Bk/9>1)
