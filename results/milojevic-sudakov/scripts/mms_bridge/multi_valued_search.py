"""Randomized local search (evidence only) for MMS(n,k) counterexamples among vectors with <=5 distinct values.
Count is exact given the sign pattern; any hit would be re-checked exactly."""
import sys, itertools, time, numpy as np
from math import comb
k=int(sys.argv[1]); n=int(sys.argv[2]); secs=float(sys.argv[3]); rng=np.random.default_rng(int(sys.argv[4]))
star=comb(n-1,k-1); best=None; t0=time.time(); evals=0
def setup(ms):
    tup=[t for t in itertools.product(*[range(min(m,k)+1) for m in ms]) if sum(t)==k]
    I=np.array(tup); W=np.array([np.prod([comb(m,i) for m,i in zip(ms,t)]) for t in tup],dtype=float)
    return I,W
while time.time()-t0<secs:
    L=int(rng.integers(4,6))
    cuts=np.sort(rng.choice(np.arange(1,n),L-1,replace=False)); ms=np.diff(np.r_[0,cuts,n])
    I,W=setup(ms)
    vals=np.sort(rng.normal(size=L)*rng.exponential(size=L))[::-1]
    def cnt(vals):
        vals=vals-(ms*vals).sum()/n
        s=I@vals; return W[s>=-1e-12].sum()
    c=cnt(vals)
    for step in range(300):
        nv=vals+rng.normal(size=L)*0.3*np.abs(vals).mean()*(0.97**step)
        nc=cnt(nv); evals+=1
        if nc<=c: vals,c=nv,nc
    if best is None or c<best[0]: best=(c,tuple(ms),tuple(np.round(vals-(ms*vals).sum()/n,4)))
print(f"k={k} n={n}: {evals} evals; best ratio count/star = {best[0]/star:.6f} ({'NO counterexample found' if best[0]>=star else 'CANDIDATE'}) mults={best[1]}")
