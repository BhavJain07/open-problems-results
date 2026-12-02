"""For a witness graph W (k-regular, C4-free, every vertex in (k-1)/2 triangles): for EVERY root vertex v and random
choices, relabel W into the hand-lemma normal form (exactly as LEMMA.md 2d prescribes), check it satisfies the base CNF,
then descend with the lex generators and check the end point satisfies the full symmetry-broken CNF."""
import sys, random, itertools
from pysat.solvers import Solver
sys.path.insert(0,'.')
from gen_general import build
def normal_form(adj, n, k, v, rng):
    N = sorted(adj[v]); rng.shuffle(N)
    matched = [u for u in N if adj[u] & set(N)]; vstar = [u for u in N if not adj[u] & set(N)]
    assert len(vstar) == 1 and len(matched) == k - 1
    pairs = []; left = set(matched)
    while left:
        u = min(left, key=lambda z: N.index(z)); p = (adj[u] & set(N)).pop(); pairs.append((u, p)); left -= {u, p}
    rng.shuffle(pairs)
    lab = {v: 0}; Uord = [z for pr in pairs for z in pr] + [vstar[0]]
    for i, u in enumerate(Uord): lab[u] = i + 1
    nxt = k + 1; Nset = set(N)
    for u in Uord:
        A = list(adj[u] - Nset - {v})
        # internal matching of A, unmatched vertex(es) last; random pair order
        prs = []; rest = set(A)
        for a in A:
            if a in rest:
                m = adj[a] & rest
                if m: b = m.pop(); prs.append((a, b) if rng.random() < .5 else (b, a)); rest -= {a, b}
        rng.shuffle(prs)
        seq = [z for pr in prs for z in pr] + sorted(rest)
        assert len(rest) == (1 if u != vstar[0] else 0), (u, rest)
        for z in seq: lab[z] = nxt; nxt += 1
    Dv = [z for z in range(n) if z not in lab]; rng.shuffle(Dv)
    for z in Dv: lab[z] = nxt; nxt += 1
    return frozenset(tuple(sorted((lab[a], lab[b]))) for a in range(n) for b in adj[a] if a < b)
def main(edges, n, k, trials):
    adj = {i: set() for i in range(n)}
    for a, b in edges: adj[a].add(b); adj[b].add(a)
    base, _, info = build(n, k, sym=False); full, _, _ = build(n, k, sym=True)
    gens, order, xv = info['gens'], info['order'], info['xvars']
    vec = lambda E, g: [1 if tuple(sorted((g[p], g[q]))) in E else 0 for p, q in order]
    idg = list(range(n)); rng = random.Random(1); okb = okf = steps = 0; tot = 0
    with Solver(name='cadical153', bootstrap_with=base) as sb, Solver(name='cadical153', bootstrap_with=full) as sf:
        for v in range(n):
            for _ in range(trials):
                E = normal_form(adj, n, k, v, rng); tot += 1
                assum = lambda E: [xv[e] if e in E else -xv[e] for e in xv]
                okb += sb.solve(assumptions=assum(E))
                while True:
                    cur = vec(E, idg); better = None
                    for g in gens:
                        if vec(E, g) < cur: better = g; break
                    if better is None: break
                    target = vec(E, better)
                    inv = [0] * n
                    for i_, gi in enumerate(better): inv[gi] = i_
                    E = frozenset(tuple(sorted((inv[a], inv[b]))) for a, b in E); steps += 1
                    assert vec(E, idg) == target and target < cur
                okf += sf.solve(assumptions=assum(E))
    print('n=%d k=%d: %d relabellings (every root), normal form satisfies base CNF: %d/%d; after %d descent steps, satisfies sym CNF: %d/%d' % (n, k, tot, okb, tot, steps, okf, tot))
if __name__ == '__main__':
    import ast
    n, k, f, trials = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
    txt = open(f).read(); edges = ast.literal_eval(txt[txt.index('edges:') + 6:].strip().splitlines()[0])
    main(edges, n, k, trials)
