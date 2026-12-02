"""Positive control + exhaustive orbit test for the gen46 scheme on small (n,k)."""
import sys, itertools, time
from pysat.solvers import Solver
sys.path.insert(0, '.')
from gen_general import build
n, k = int(sys.argv[1]), int(sys.argv[2]); limit = int(sys.argv[3]) if len(sys.argv) > 3 else 10**6
prefix = int(sys.argv[4]) if len(sys.argv) > 4 else 400
def enum(sym):
    cl, pool, info = build(n, k, sym=sym, prefix=prefix)
    xv = info['xvars']; keys = list(xv)
    sols = []
    with Solver(name='cadical153', bootstrap_with=cl) as s:
        while s.solve() and len(sols) < limit:
            mdl = set(l for l in s.get_model() if l > 0)
            E = frozenset(e for e in keys if xv[e] in mdl)
            sols.append(E)
            s.add_clause([-xv[e] if e in E else xv[e] for e in keys])
    return sols, info
t = time.time()
A, info = enum(False); B, _ = enum(True)
print('n=%d k=%d D=%d: base solutions %d, sym solutions %d (%.1fs)' % (n, k, len(info['D']), len(A), len(B), time.time() - t))
if len(A) >= limit: print('limit hit; orbit test skipped'); sys.exit()
gens, order = info['gens'], info['order']
def act(E, g): return frozenset(tuple(sorted((g[a], g[b]))) for a, b in E)
def vec(E, g=None):
    if g is None: return [1 if tuple(sorted(p)) in E else 0 for p in order]
    return [1 if tuple(sorted((g[p], g[q]))) in E else 0 for p, q in order]
def sb_ok(E): return all(vec(E) <= vec(E, g) for g in gens)
Aset = set(A); Bset = set(B)
assert Bset <= Aset, 'sym solution not a base solution'
# check every gen preserves base solution set
assert all(act(E, g) in Aset for E in A for g in gens), 'generator does not preserve solutions'
# orbits
left = set(A); orbits = []
while left:
    E = left.pop(); orb = {E}; fr = [E]
    while fr:
        F = fr.pop()
        for g in gens:
            G = act(F, g)
            if G not in orb: orb.add(G); fr.append(G)
    left -= orb; orbits.append(orb)
okpy = {E for E in A if sb_ok(E)}
print('orbits %d; every orbit hit by CNF-sym solutions: %s; CNF sym sols == python lex check: %s' % (
    len(orbits), all(o & Bset for o in orbits), okpy == Bset))
for E in B[:1]: print('witness', sorted(E))
