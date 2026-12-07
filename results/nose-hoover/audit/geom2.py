"""Geometric check v2: rotation number of P-orbits via weighted Birkhoff averages (Das-Yorke
weights, super-convergent on invariant circles) of angle increments measured in the linear
eigen-coordinates; omega-area enclosed by the orbit via shoelace in exact area coords
X = e^{-z^2/2}(e^{-x*^2/2}-e^{-x^2/2}), Z = z.  Fit rho(A) - theta/2pi.  scipy DOP853 only."""
import math, sys
import numpy as np
from scipy.integrate import solve_ivp
name = sys.argv[1]
xs, th0, kp, A00, A01, A10 = {
 'g1': (1.214452649997515, 0.16449685963809, -0.0021145341, 0.51175995208684, 0.44085315, -1.67425762),
 'g2': (2.802672563199698, 0.23373872463908, -0.0057614514, 0.10199493176964, -0.2823455, 3.50491519)}[name]
def f(t, y):
    x, p, z = y
    return [p, -x - z * p, p * p - 1]
def ev(t, y): return y[1]
ev.direction = -1
def P(x, z):
    sol = solve_ivp(f, (0, 30), [x, 0.0, z], method='DOP853', rtol=1e-13, atol=1e-14, events=ev)
    for te, ye in zip(sol.t_events[0], sol.y_events[0]):
        if te > 1e-6 and ye[0] > 0:
            return ye[0], ye[2]
ex = math.exp(-xs**2/2); g = xs*ex
B = np.array([[A00, g*A01], [A10/g, A00]])
w, V = np.linalg.eig(B); k = int(np.argmax(w.imag)); v = V[:, k]
Vi = np.linalg.inv(np.array([v, v.conj()]).T)
rows = []
for d in [0.004, 0.008, 0.012, 0.016]:
    u = (xs + d, 0.0); pts = [u]; n = 500
    for _ in range(n):
        u = P(*u); pts.append(u)
    pts = np.array(pts)
    X = np.exp(-pts[:, 1]**2/2)*(ex - np.exp(-pts[:, 0]**2/2)); Z = pts[:, 1]
    zc = Vi[0, 0]*X + Vi[0, 1]*Z
    dth = np.angle(zc[1:]/zc[:-1])
    t = (np.arange(n) + 0.5)/n; wt = np.exp(-1/(t*(1-t)))
    rho = abs(np.sum(wt*dth)/np.sum(wt))/(2*math.pi)
    ang = np.mod(np.angle(zc), 2*math.pi); o = np.argsort(ang)
    A = 0.5*abs(np.sum(X[o]*np.roll(Z[o], -1) - np.roll(X[o], -1)*Z[o]))
    rows.append((A, rho - th0))
    print('%s d=%.3f area=%.4e rho-th0=%.4e  pred kappa*A=%.4e' % (name, d, A, rho - th0, kp*A), flush=True)
r = np.array(rows)
c = np.polyfit(r[:, 0], r[:, 1], 2)
print('%s FIT rho-th0 = %.6g + %.6f A + %.3g A^2 ; d rho/dA = %.6f (pred %.6f)' % (name, c[2], c[1], c[0], c[1], kp))
