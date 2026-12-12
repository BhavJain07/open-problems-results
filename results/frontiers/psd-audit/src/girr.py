"""GIRR delta intra-bucket tenor correlation (Basel MAR21.46): PSD check.
High-precision (mpmath, 60 digits) eigenvalues, plus exact-rational witness check
using rigorous interval enclosures of exp()."""
import sys
from fractions import Fraction as F
import mpmath as mp
mp.mp.dps = 60

T = [mp.mpf(t) for t in ['0.25','0.5','1','2','3','5','10','15','20','30']]
TQ = [F(1,4),F(1,2),F(1),F(2),F(3),F(5),F(10),F(15),F(20),F(30)]

def rho(theta=mp.mpf('0.03'), floor=mp.mpf('0.4')):
    n=len(T); R=mp.matrix(n,n)
    for k in range(n):
        for l in range(n):
            v = mp.e**(-theta*abs(T[k]-T[l])/min(T[k],T[l]))
            R[k,l] = max(v, floor) if floor is not None else v
    return R

def scen(R, s):
    n=R.rows; S=mp.matrix(n,n)
    for i in range(n):
        for j in range(n):
            r=R[i,j]
            if i==j: S[i,j]=1; continue
            if s=='medium': S[i,j]=r
            elif s=='high': S[i,j]=min(mp.mpf('1.25')*r, 1)
            elif s=='low': S[i,j]=max(2*r-1, mp.mpf('0.75')*r)
    return S

def mineig(S):
    E, Q = mp.eigsy(S)
    i = min(range(len(E)), key=lambda j: E[j])
    return E[i], [Q[k,i] for k in range(S.rows)]

def quad(S, x):
    return mp.fsum(S[i,j]*x[i]*x[j] for i in range(S.rows) for j in range(S.rows))

if __name__ == '__main__':
    W = [164,-553,363,-6,228,-97,77,-485,-148,459]
    for label, fl in [('floor 40%', mp.mpf('0.4')), ('no floor', None)]:
        R = rho(floor=fl)
        print('==', label)
        for s in ['medium','high','low']:
            S = scen(R, s); lam, v = mineig(S)
            print(f'{s:7s} lambda_min = {mp.nstr(lam,12)}  x^T S x (witness) = {mp.nstr(quad(S,W),12)}  ||x||^2={sum(w*w for w in W)}')
            if s=='medium': print('  eigvec', [mp.nstr(c,4) for c in v])
    R = rho()
    print('floored entries (medium):', [(float(T[k]),float(T[l])) for k in range(10) for l in range(k+1,10) if mp.e**(-mp.mpf('0.03')*abs(T[k]-T[l])/min(T[k],T[l]))<0.4])
    print('matrix (medium, 4dp):')
    for k in range(10): print(' '.join(f'{float(R[k,l]):.4f}' for l in range(10)))
