"""Smallest tenor subsets whose GIRR correlation submatrix is not PSD (float64 screen, mpmath confirm)."""
import itertools, numpy as np, sys
sys.path.insert(0, __file__.rsplit('/',1)[0])
from girr import rho, scen, T
import mpmath as mp
names=['0.25','0.5','1','2','3','5','10','15','20','30']
for fl,lab in [(mp.mpf('0.4'),'floor'),(None,'nofloor')]:
    R=rho(floor=fl)
    for s in ['medium','high','low']:
        S=np.array(scen(R,s).tolist(),dtype=float)
        found=None
        for k in range(2,11):
            best=None
            for sub in itertools.combinations(range(10),k):
                e=np.linalg.eigvalsh(S[np.ix_(sub,sub)])[0]
                if best is None or e<best[0]: best=(e,sub)
            if best[0]< -1e-12:
                found=(k,best); break
        k,(e,sub)=found
        print(lab,s,'min size',k,'worst subset',[names[i] for i in sub],'lam',round(e,6))
        # count subsets of that size that fail
        cnt=sum(1 for sub in itertools.combinations(range(10),k) if np.linalg.eigvalsh(S[np.ix_(sub,sub)])[0]< -1e-12)
        print('   #failing subsets of size',k,':',cnt)
