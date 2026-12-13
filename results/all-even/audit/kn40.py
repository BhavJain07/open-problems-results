import sys
sys.path.insert(0, 'results/all-even/audit')
from fresh_check import *
S8 = [(0,-1),(3,-1),(-4,0),(0,0),(6,0),(-1,1),(2,1),(0,2)]
K = [-16,-9,9,12,16]
S = [(k*x, k*y, k) for k in K for (x,y) in S8]
print('n', len(S), len(set(S)), 'S8 planar all-even:', planar_all_even(S8)[0])
ok, lc, odd = is_line_all_even(S)
ks = sorted(lc.values())
print('LAE', ok, 'dirs', len(lc), 'min/max', ks[0], ks[-1], 'rank', affine_rank(S))
from collections import Counter
print('smallest counts', Counter(ks).most_common()[:0] or sorted(Counter(ks).items())[:8])
print('dirs with <=8 lines:', [(v,k) for v,k in lc.items() if k <= 8])
print('dirs with <=12 lines:', [(v,k) for v,k in lc.items() if k <= 12])
print('all-even 3D:', is_all_even_3d(S, lc))
# generic projection, admissible heights
for (a,b) in [(101,10202),(1009,1018081),(7919, 62710561)]:
    A = [(x + a*z, y + b*z) for x,y,z in S]
    pae, lcA = planar_all_even(A)
    rows, cls = admissible_rows(A)
    r = rank_mod_p(rows, len(A), 2147483647)
    print('proj', (a,b), 'inj', len(set(A))==len(A), 'dirsA', len(lcA), 'planarAE', pae, 'nullity', len(A)-r,
          'z adm', check_height_vector(rows, [s[2] for s in S]))
