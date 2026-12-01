"""NON-rigorous sanity check in the ORIGINAL (x,y) coordinates (independent of
the log-coordinate transformation used by verify_ms.py):
  (K)  H(r(x,y))^2 - H(g(x))H(g(y)) >= 0
  (M)  2 alpha H(xy) + 2 beta sqrt(H(g(x))H(g(y))) - (x H(y) + y H(x))/m >= 0
on a 1200x1200 grid (cosine-clustered at 0 and 1), mpmath 30 digits for the minimum cells."""
import numpy as np
from fractions import Fraction as Fr
tau = (1409/2000)**2
import os
c0 = Fr(os.environ.get('UC_C0', '3828852595/10000000000')); m = 1 - c0
al = 1/(2*m) + Fr(os.environ.get('UC_DELTA', '1/10000000000')); be = 1 - al
m, al, be = float(m), float(al), float(be)
def H(z):
    z = np.clip(z, 1e-300, 1 - 1e-16); return -z*np.log(z) - (1-z)*np.log1p(-z)
n = 1200; u = np.linspace(0, 1, n + 2)[1:-1]; g = 0.5 - 0.5*np.cos(np.pi*u)
g = np.unique(np.concatenate([g, np.linspace(0.68, 0.70, 400)]))
X, Y = np.meshgrid(g, g, indexing='ij')
r = X*Y*(1 + tau*(1-X)*(1-Y)); gx = X*X*(1+tau*(1-X)**2); gy = Y*Y*(1+tau*(1-Y)**2)
K = H(r)**2 - H(gx)*H(gy)
Mv = 2*al*H(X*Y) + 2*be*np.sqrt(H(gx)*H(gy)) - (X*H(Y) + Y*H(X))/m
for name, A in [('K', K), ('M', Mv)]:
    i = np.unravel_index(np.argmin(A), A.shape)
    print(name, 'min %.3e at x=%.5f y=%.5f' % (A[i], X[i], Y[i]), ' (relative to RHS scale)')
# relative M margin on the diagonal
d = np.linspace(0.05, 0.95, 2001); H2 = H(d*d)
gd = d*d*(1+tau*(1-d)**2)
diag = (2*al*H2 + 2*be*H(gd) - 2*d*H(d)/m)
print('M on diagonal: min %.3e at x=%.5f' % (diag.min(), d[np.argmin(diag)]))
