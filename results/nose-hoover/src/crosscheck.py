"""Non-rigorous independent cross-check of the twist coefficient: measure the rotation number of
orbits of the return map near the fixed point (scipy DOP853) and compare with
rho(z) = theta/2pi + tau |z|^2 / (2 pi) + O(|z|^4), z the eigen-coordinate used in nh_proof."""
import sys, numpy as np
sys.path.insert(0, '../work')
from explore import ret
from nh_proof import F, normal_form_2d
from flint import arb

def rotnum(u0, start, Vi, n=1500):
    pts = [np.array(start)]
    for _ in range(n):
        pts.append(ret(pts[-1][0], pts[-1][1])[0])
    ang = np.unwrap([np.angle((Vi @ (p-np.array(u0)))[0]) for p in pts])
    return (ang[-1]-ang[0])/(2*np.pi*n)

for u0 in ([1.21445265000, 0.0], [2.8026725632, 0.0]):
    T, _ = F([arb(u0[0]), arb(u0[1])], 3)
    nf = normal_form_2d(T)
    A = np.array([[float(T[i].coef(e).mid()) for e in [(1,0),(0,1)]] for i in range(2)])
    lam = complex(float(nf['lam'].real.mid()), float(nf['lam'].imag.mid()))
    v = np.array([A[0,1], lam-A[0,0]]); V = np.array([v, v.conj()]).T; Vi = np.linalg.inv(V)
    th = float(nf['theta'].mid()); tau = float(nf['tau'].mid())
    print('orbit', u0, 'theta', th, 'tau', tau)
    for d in [0.01, 0.02, 0.04]:
        z = (Vi @ np.array([d, 0]))[0]
        rn = rotnum(u0, [u0[0]+d, u0[1]], Vi)
        print('  d=%.3f |z|^2=%.3e measured rho=%.8f  predicted theta+tau|z|^2/2pi=%.8f' % (d, abs(z)**2, rn, th + tau*abs(z)**2/(2*np.pi)))
