# Exact proof that the period-2 zigzag transfer AB (cylinder W=6) has non-real eigenvalues,
# and that the layer kernel A is indefinite. Integer matrices, sympy exact arithmetic.
import sympy as sp
from probe import rows, mat
W=6; R=rows(W)
A=sp.Matrix(mat(R,0,W).astype(int)); B=sp.Matrix(mat(R,1,W).astype(int))
x=sp.symbols('x')
p=(A*B).charpoly(x).as_expr()
f=sp.factor_list(p)
deg=sp.degree(p,x); nreal=sp.Poly(p,x).count_roots()   # real roots with multiplicity
print("deg",deg,"real roots (with mult.)",nreal,"=> non-real eigenvalues:",deg-nreal)
print("factors:",[ (sp.degree(q,x),m) for q,m in f[1]])
v=sp.Matrix([1 if i==0 else 0 for i in range(len(R))])
# indefiniteness of A: exhibit min eigenvalue exactly
pa=sp.Poly(A.charpoly(x).as_expr(),x)
print("A has negative eigenvalue:", any(r<0 for r in sp.real_roots(pa)), "min =",min(sp.real_roots(pa)))
for q,m in f[1]:
    P=sp.Poly(q,x); print("factor",q,"mult",m,"real roots:",len(sp.real_roots(P)),"of",P.degree(),"disc",sp.discriminant(q,x))
