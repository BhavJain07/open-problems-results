import sys; sys.path.insert(0,'.')
from kp_edgeins import *
S = Search(7, complete(7), k=2, verbose=False)
r = S.run(count_all=True)
print('K7 2-planar labelled complete states (mod mirror):', len(S.complete_states))
U = set(S.canon_unlabelled(M) for M in S.complete_states)
print('K7 unlabelled simple 2-planar drawings (up to homeomorphism incl. mirror):', len(U))
# crossing counts of each class
for u in U:
    M = next(M for M in S.complete_states if S.canon_unlabelled(M)==u)
    print('  crossings:', M.nnodes-7, 'max per edge', max(M.ncross), 'edges with 2/1/0 crossings:', [M.ncross.count(j) for j in (2,1,0)])
S1 = Search(7, complete(7), k=1, verbose=False); print('K7 1-planar', S1.run())
for name,n,E in [('K8-e',8,[e for e in complete(8) if e!=(0,1)]),
                 ('K8-P3',8,[e for e in complete(8) if e not in [(0,1),(1,2)]]),
                 ('K8-2K2',8,[e for e in complete(8) if e not in [(0,1),(2,3)]])]:
    for mode in ('simple','general'):
        print(name, mode, decide(n,E,k=2,mode=mode,verbose=False), flush=True)
