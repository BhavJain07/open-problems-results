"""Solver-level positive/negative controls for scripts/ae3.py (audit 2026-12-12)."""
import sys, time
sys.path.insert(0, 'results/all-even/scripts')
sys.path.insert(0, 'results/all-even/audit')
import ae3
from fresh_check import is_line_all_even, affine_rank, load

S8 = [(0,-1),(3,-1),(-4,0),(0,0),(6,0),(-1,1),(2,1),(0,2)]
K = [-16,-9,9,12,16]
KN40 = [(k*x, k*y, k) for k in K for (x, y) in S8]

def run(name, U, G, mode, extra=(), spanning=False):
    t = time.time()
    U2, orb, norb, cl, xo, nv = ae3.build(U, G, mode, verbose=False)
    sols = ae3.solve(U2, orb, norb, cl, xo, extra_clauses=extra, spanning=spanning, verbose=False)
    res = 'SAT' if sols else 'UNSAT'
    msg = f'{name}: {res} ({time.time()-t:.1f}s)'
    if sols:
        S = sols[0]
        ok, lc, odd = is_line_all_even(S)
        msg += f' |S|={len(S)} LAE(fresh)={ok} affrank={affine_rank(S)}'
    print(msg, flush=True)
    return sols

I = [ae3.I3]
# 1. KN40 as universe: LAE spanning must be SAT; AE must be UNSAT (consistent with weak conj.)
run('KN40 universe, lae, spanning', KN40, I, 'lae', spanning=True)
run('KN40 universe, ae', KN40, I, 'ae')  # (67 s)
# 2. Problem-9.2-style pipeline positive control (cheap version): U = KN40, every vertical
#    line of U required (as in p92_batch.py), spanning -> must be SAT
B = sorted({(x, y) for x, y, z in KN40})
U2, orb, norb, cl, xo, nv = ae3.build(KN40, I, 'lae', verbose=False)
extra = [sorted({orb[p] for p in U2 if (p[0], p[1]) == b}) for b in B]
t = time.time()
sols = ae3.solve(U2, orb, norb, cl, xo, extra_clauses=extra, spanning=True, verbose=False)
print(f'base-pipeline control |B|={len(B)} |U|={len(U2)}:', 'SAT' if sols else 'UNSAT',
      f'({time.time()-t:.1f}s)', (len(sols[0]), is_line_all_even(sols[0])[0], affine_rank(sols[0])) if sols else '', flush=True)
# 3. Reproduce T_d in [-4,4]^3 (should find the 316-point set or its mirror)
G = ae3.gen_group(ae3.GROUPS['Td'])
sols = run('Td [-4,4]^3 lae spanning', ae3.box(4, 4, 4, center=True), G, 'lae', spanning=True)
if sols:
    P = set(load('results/all-even/dl/byigitt/points.txt'))
    S = set(sols[0])
    print('   equals byigitt set:', S == P, ' equals mirror:', S == {(-a, -b, -c) for a, b, c in P})
# 4. T in [-3,3]^3 none (claimed)
run('T [-3,3]^3 lae spanning', ae3.box(3, 3, 3, center=True), ae3.gen_group(ae3.GROUPS['T']), 'lae', spanning=True)
# 5. small-box reproductions of the all-even UNSAT claims
for bx in [(3, 3, 3), (4, 3, 3), (4, 4, 3), (4, 4, 4)]:
    run(f'ae box {bx}', ae3.box(*bx), I, 'ae')
