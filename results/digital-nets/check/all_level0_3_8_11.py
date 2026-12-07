# Cross-check of the level-0 classification for (3,8,11) without GL-deduplication:
# every [11,3,>=6] code (column multiset over F2^3, zero allowed) -> its 8x11 parity-check H.
import sys; sys.path.insert(0,'src')
from level0 import multisets, parity, dual_basis
N=8; cfgs=[]
for cnt in multisets(list(range(N)),11):
    if all(sum(cnt[v] for v in range(N) if parity(f&v))>=6 for f in range(1,N)):
        cols=[]; [cols.extend([v]*c) for v,c in enumerate(cnt)]
        H,rk=dual_basis(cols,3,11); assert rk==8; cfgs.append((cnt,H))
print(len(cfgs),"multisets", file=sys.stderr)
print("3 8 11"); print(len(cfgs))
for cnt,H in cfgs: print(' '.join(map(str,H)))
