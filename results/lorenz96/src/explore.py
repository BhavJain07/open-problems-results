import numpy as np
from scipy.integrate import solve_ivp
N,F=5,8.0
def f(t,x):
    return (np.roll(x,-1)-np.roll(x,2))*np.roll(x,1)-x+F
def jac(x):
    J=-np.eye(N)
    for i in range(N):
        ip,im1,im2=(i+1)%N,(i-1)%N,(i-2)%N
        J[i,ip]+=x[im1]; J[i,im2]-=x[im1]; J[i,im1]+=x[ip]-x[im2]
    return J
x0=F*np.ones(N); x0[0]+=0.01
s=solve_ivp(f,(0,200),x0,rtol=1e-10,atol=1e-10)
x=s.y[:,-1]
# Lyapunov spectrum
def fz(t,z):
    X=z[:N]; Q=z[N:].reshape(N,N)
    return np.concatenate([f(t,X),(jac(X)@Q).ravel()])
Q=np.eye(N); S=np.zeros(N); T=0
for k in range(400):
    z=solve_ivp(fz,(0,1),np.concatenate([x,Q.ravel()]),rtol=1e-9,atol=1e-9).y[:,-1]
    x=z[:N]; Q,R=np.linalg.qr(z[N:].reshape(N,N)); S+=np.log(abs(np.diag(R))); Q=Q*np.sign(np.diag(R))
print("lyap",S/400)
s=solve_ivp(f,(0,2000),x,rtol=1e-10,atol=1e-10,dense_output=True,max_step=0.01)
X=s.y
print("mean",X.mean(1),"std",X.std(1),"min",X.min(1),"max",X.max(1))
np.save("../work/traj.npy",X[:,::5])
