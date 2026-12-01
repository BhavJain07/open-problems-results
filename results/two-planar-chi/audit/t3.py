import sys; sys.path.insert(0,'.')
from kp_edgeins import *
S = Search(7, complete(7), k=1, verbose=True)
print(S.E)
r = S.run(time_limit=120)
print(r, S.nodes, [len(L) for L in S.levels])
