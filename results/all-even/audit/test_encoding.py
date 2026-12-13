"""Audit test: does scripts/ae3.py generate exactly the right parity constraints?
For an assignment S we evaluate every generated XOR and compare the number of
violated XORs with an independent count from fresh_check.py:
   [|S| odd] + #{d in D(U): n_S(d) odd} + #{u in N(U): m_S(u) odd}   (ae mode, trivial group)
where D(U) = primitive secant directions of the universe U, N(U) = primitive d1 x d2."""
import sys, random, itertools
sys.path.insert(0, 'results/all-even/scripts')
sys.path.insert(0, 'results/all-even/audit')
import ae3
from fresh_check import prim, line_counts, plane_count, load

def eval_violations(U, orb, norb, clauses, xors, S):
    val = {}
    Sset = set(S)
    for p in U:
        val[orb[p]] = val.get(orb[p], False) or (p in Sset)
    for c in clauses:
        if len(c) >= 3 and c[0] < 0 and all(x > 0 for x in c[1:]):
            val[-c[0]] = any(val[x] for x in c[1:])
    bad = 0
    for vs, rhs in xors:
        par = False
        for v in vs:
            par ^= val[v]
        if par != rhs:
            bad += 1
    return bad

def independent(U, S, mode):
    D = sorted({prim(tuple(b - a for a, b in zip(p, q)))[0] for p, q in itertools.combinations(U, 2)})
    lc = line_counts(S) if len(S) > 1 else {}
    cnt = int(len(S) % 2 == 1)
    for d in D:
        k = lc.get(d, len(S))
        cnt += k % 2
    if mode == 'ae':
        N = set()
        for a, b in itertools.combinations(D, 2):
            u = (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
            N.add(prim(u)[0])
        for u in N:
            cnt += plane_count(S, u) % 2
    return cnt

random.seed(20261212)
ok = True
for (a, b, c) in [(3, 3, 3), (4, 3, 3), (4, 4, 3)]:
    U = ae3.box(a, b, c)
    for mode in ('ae', 'lae'):
        U2, orb, norb, cl, xo, nv = ae3.build(U, [ae3.I3], mode, verbose=False)
        for trial in range(25):
            k = random.randint(2, len(U))
            S = random.sample(U2, k)
            e = eval_violations(U2, orb, norb, cl, xo, S)
            i = independent(U2, S, mode)
            if e != i:
                ok = False
                print('MISMATCH', (a, b, c), mode, len(S), e, i)
        print('box', (a, b, c), mode, 'xors', len(xo), 'random tests done', flush=True)

# group-invariant instances: verdict on the 164- and 316-point sets inside [-4,4]^3
base = 'results/all-even/'
U = ae3.box(4, 4, 4, center=True)
for g, f in [('T', 'results/lae_T_164.txt'), ('T', 'results/lae_T_180.txt'), ('Td', 'dl/byigitt/points.txt')]:
    G = ae3.gen_group(ae3.GROUPS[g])
    U2, orb, norb, cl, xo, nv = ae3.build(U, G, 'lae', verbose=False)
    S = load(base + f)
    print(g, f, '|G|=', len(G), 'violated LAE xors:', eval_violations(U2, orb, norb, cl, xo, S))
    # remove one orbit -> should violate something
    p0 = S[0]
    S2 = [p for p in S if orb[p] != orb[p0]]
    print('   minus one orbit: violated', eval_violations(U2, orb, norb, cl, xo, S2))
print('ALL RANDOM TESTS MATCH' if ok else 'MISMATCHES FOUND')
