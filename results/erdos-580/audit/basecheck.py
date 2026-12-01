"""Audit: semantic check of runs/base<m>.cnf (the file actually hashed into every certificate).
P(A) := A <=_lex A^tau for every adjacent transposition tau inside L or inside S, A = upper triangle row-major,
vertex order L(0..m-1) then S(m..2m-1); implemented directly from the definition (own code).
(a) m<=4 exhaustive: {edge assignments extendable to a model of base} == {L-degrees exactly m, S indep., P}.
(b) m=5..12 sampled: random hosts (degree-preserving random walk), descended to P by own descent -> must satisfy base.
(c) m=5..12 sampled: random models of base (random phases) -> must have exact degrees and satisfy P."""
import sys, random, itertools
from pysat.formula import CNF
from pysat.solvers import Solver
R = __file__.rsplit('/', 1)[0] + '/../runs'

def varmap(m):
    var = {}; c = 0
    for u in range(m):
        for v in range(u + 1, m): c += 1; var[(u, v)] = c
    for u in range(m):
        for s in range(m, 2 * m): c += 1; var[(u, s)] = c
    return var, c

def key(A, n):  # upper triangle row-major
    return tuple(A[i][j] for i in range(n) for j in range(i + 1, n))

def swap(A, i, j):
    n = len(A); p = list(range(n)); p[i], p[j] = j, i
    return [[A[p[r]][p[c]] for c in range(n)] for r in range(n)]

def P(A, m):
    n = 2 * m; k = key(A, n)
    for g in (range(m - 1), range(m, 2 * m - 1)):
        for i in g:
            if key(swap(A, i, i + 1), n) < k: return False
    return True

def descend(A, m):
    n = 2 * m
    while True:
        k = key(A, n); moved = False
        for g in (range(m - 1), range(m, 2 * m - 1)):
            for i in g:
                B = swap(A, i, i + 1)
                if key(B, n) < k: A = B; moved = True; break
            if moved: break
        if not moved: return A

def degok(A, m):
    return all(sum(A[u]) == m for u in range(m)) and all(A[s][t] == 0 for s in range(m, 2 * m) for t in range(m, 2 * m))

def assum(A, var):
    return [(x if A[u][w] else -x) for (u, w), x in var.items()]

def from_model(model, var, m):
    s = set(l for l in model if l > 0); n = 2 * m
    A = [[0] * n for _ in range(n)]
    for (u, w), x in var.items():
        if x in s: A[u][w] = A[w][u] = 1
    return A

def random_host(m, rng, steps):
    n = 2 * m
    A = [[0] * n for _ in range(n)]
    for u in range(m):
        for s in range(m, n): A[u][s] = A[s][u] = 1
    for _ in range(steps):
        t = rng.random()
        if t < 0.4:  # u-s -> u-s' (s' not adjacent)
            u = rng.randrange(m); s = rng.randrange(m, n); s2 = rng.randrange(m, n)
            if A[u][s] and not A[u][s2]: A[u][s] = A[s][u] = 0; A[u][s2] = A[s2][u] = 1
        elif t < 0.7:  # u-a, v-b -> u-v + a-b? keep it simple: remove u-x, v-y (x,y any), add u-v, x-y only if x,y in L
            u, v = rng.sample(range(m), 2); x = rng.randrange(n); y = rng.randrange(n)
            if len({u, v, x, y}) == 4 and A[u][x] and A[v][y] and not A[u][v]:
                if x >= m and y >= m:   # remove u-x, v-y, add u-v : L-degrees drop 1 each -> add back? no: u,v lose 1 gain 1
                    A[u][x] = A[x][u] = 0; A[v][y] = A[y][v] = 0; A[u][v] = A[v][u] = 1
        else:  # reverse: remove u-v (L-L), add u-x, v-y with x,y in S
            u, v = rng.sample(range(m), 2); x = rng.randrange(m, n); y = rng.randrange(m, n)
            if A[u][v] and x != y and not A[u][x] and not A[v][y]:
                A[u][v] = A[v][u] = 0; A[u][x] = A[x][u] = 1; A[v][y] = A[y][v] = 1
    assert degok(A, m)
    # random relabel inside L and inside S
    pl = list(range(m)); rng.shuffle(pl); ps = list(range(m, n)); rng.shuffle(ps); p = pl + ps
    return [[A[p[r]][p[c]] for c in range(n)] for r in range(n)]

if __name__ == '__main__':
    rng = random.Random(580)
    for m in range(3, 13):
        cnf = CNF(from_file=f'{R}/base{m}.cnf'); var, ne = varmap(m)
        s = Solver(name='cd15', bootstrap_with=cnf.clauses)
        assert s.solve(), 'base UNSAT!'
        if m <= 4:
            n = 2 * m; keys = list(var)
            good = set(); proj = set()
            for bits in itertools.product((0, 1), repeat=len(keys)):
                A = [[0] * n for _ in range(n)]
                for (u, w), b in zip(keys, bits): A[u][w] = A[w][u] = b
                if degok(A, m) and P(A, m): good.add(bits)
                if degok(A, m):
                    if s.solve(assumptions=assum(A, var)): proj.add(bits)
            # also nothing outside exact-degree extends: check with blocking enumeration
            cnt = 0; s2 = Solver(name='cd15', bootstrap_with=cnf.clauses)
            while s2.solve():
                mod = s2.get_model(); bits = tuple(1 if mod[var[k] - 1] > 0 else 0 for k in keys); cnt += 1
                assert bits in good, 'model outside predicate'
                s2.add_clause([-var[k] if b else var[k] for k, b in zip(keys, bits)])
            print(f'm={m} exhaustive: P-hosts={len(good)} base-extendable={len(proj)} projected-models={cnt} equal={good == proj and cnt == len(good)}', flush=True)
            continue
        N = 400 if m <= 10 else 200
        okb = 0
        for t in range(N):
            A = descend(random_host(m, rng, 30 * m * m), m)
            assert degok(A, m) and P(A, m)
            okb += s.solve(assumptions=assum(A, var))
        okc = 0
        for t in range(N // 2):
            s.set_phases([rng.choice((1, -1)) * x for x in range(1, ne + 1)])
            assert s.solve()
            A = from_model(s.get_model(), var, m)
            okc += degok(A, m) and P(A, m)
        print(f'm={m} sampled: P-hosts satisfying base {okb}/{N}; base models with exact degree & P {okc}/{N//2}', flush=True)
