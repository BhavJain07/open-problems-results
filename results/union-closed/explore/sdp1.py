# Feasibility SDP for the "conditionally-PSD" relaxation of Liu's criterion.
# Find w0, PSD k, vector l with
#   Psi = k + (l_i+l_j)/2 <= (1-w0) K,   w0 h(x_i x_j) + Psi >= R_ij/(2m) ,  maximize slack t.
import numpy as np, cvxpy as cp, sys
def h(x):
    x=np.clip(x,0,1); out=np.zeros_like(x)
    m=(x>0)&(x<1); y=x[m]; out[m]=-y*np.log(y)-(1-y)*np.log(1-y); return out
def grid(n):
    # cluster near 0 and 1
    t=np.linspace(0,1,n); x=0.5-0.5*np.cos(np.pi*t); return x
def solve(c, n=60, proto='ex5', par=1.0, rel=True, verbose=False):
    m=1-c; x=grid(n); X,Y=np.meshgrid(x,x,indexing='ij')
    if proto=='ex5': r=X*Y+par**2*X*(1-X)*Y*(1-Y)
    elif proto=='ex4':  # a(x)=par constant
        r=X*Y+par**2*(np.minimum(X,Y)-X*Y)
    K=h(r); H0=h(X*Y); R=X*h(Y)+Y*h(X)
    k=cp.Variable((n,n),PSD=True); l=cp.Variable(n); w0=cp.Variable(); t=cp.Variable()
    one=np.ones(n)
    Psi=k+(cp.reshape(l,(n,1),order='C')@one[None,:]+one[:,None]@cp.reshape(l,(1,n),order='C'))/2
    cons=[Psi<=(1-w0)*K - t*0, w0*H0+Psi>=R/(2*m)+t*(R+1e-3)*0+t, w0>=0, w0<=1]
    if not rel: cons.append(l==0)
    p=cp.Problem(cp.Maximize(t),cons+[t<=1])
    p.solve(solver='CLARABEL',verbose=verbose)
    return p.status, t.value, w0.value
if __name__=='__main__':
    for c in [0.3828,0.38288,0.3829,0.3830,0.3831]:
        for rel in [False,True]:
            print(c, rel, solve(c,n=int(sys.argv[1]) if len(sys.argv)>1 else 50, rel=rel))
