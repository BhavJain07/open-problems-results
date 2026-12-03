import numpy as np
from scipy.optimize import brentq
from fc_feasibility import feasible, kappa_needed, kappa_avail
# Small-x_1 regime: with a<=r=1/(T-1), (U)+(L: d_+>=Q) give w(1-r)<=1/T, i.e. w<=(T-1)/(T(T-2)).
# (W) forces w>=w_lo(T). Contradiction iff w_lo(T) > (T-1)/(T(T-2)).
def wlo(T):
    r=1/(T-1); return (3-np.sqrt(9-4*(1+r)))/(2*(1+r))
g=lambda T: wlo(T)-(T-1)/(T*(T-2))
TW=brentq(g,3.3,4.0); print("T_W (small-x1 regime excluded iff T>T_W) =",TW, " 1/T_W =",1/TW)
# exact form: solve symbolically
import sympy as sp
T=sp.symbols('T',positive=True)
r=1/(T-1); w=(T-1)/(T*(T-2))
expr=sp.together((1+r)*w**2-3*w+1)   # =0 at threshold (w on lower root)
num=sp.factor(sp.numer(expr)); print("threshold polynomial numerator:",num)
print([sp.N(x) for x in sp.solve(sp.numer(expr),T)])
print()
print(" T     kneed   G_needed   G_conj=3rho-2rho^2   margin")
for Tv in [3.74,3.75,3.76,3.78,3.8,3.85,3.9,3.95,4.0]:
    kn=kappa_needed(Tv,tol=1e-3)
    if kn==float('inf'): print(f"{Tv:.3f}  inf"); continue
    Gn=brentq(lambda G: kappa_avail(Tv,G)-kn,0.3,1.0)
    rho=1/(Tv-1); Gc=3*rho-2*rho**2
    print(f"{Tv:.3f} {kn:7.3f}  {Gn:8.4f}   {Gc:8.4f}   {Gc-Gn:+.4f}")
