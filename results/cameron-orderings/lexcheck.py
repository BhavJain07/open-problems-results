"""Check that Cameron's lexicographic orders (field ordered arbitrarily, F_q^n
ordered lexicographically with the last coordinate most significant) are
compatible rule orders: their canonical forms lie in reps/qQnN.txt (q prime)."""
import sys, itertools
q = int(sys.argv[1]); n = int(sys.argv[2]); N = q ** n
V = [[(x // q ** i) % q for i in range(n)] for x in range(N)]
enc = lambda v: sum((c % q) * q ** i for i, c in enumerate(v))
def canon(order):
    basis = []; spanset = {0}
    for x in order:
        if x not in spanset:
            basis.append(V[x])
            spanset = {enc([a + c * b for a, b in zip(V[s], V[x])]) for s in spanset for c in range(q)}
    coord = {}
    for cs in itertools.product(range(q), repeat=n):
        v = [0] * n
        for c, b in zip(cs, basis): v = [a + c * bb for a, bb in zip(v, b)]
        coord[enc(v)] = enc(list(cs))
    return tuple(coord[x] for x in order)
reps = set(tuple(map(int, l.split())) for l in open(f'reps/q{q}n{n}.txt'))
ok = 0; tot = 0
for sigma in itertools.permutations(range(q)):
    order = sorted(range(N), key=lambda x: tuple(sigma.index(V[x][i]) for i in range(n - 1, -1, -1)))
    tot += 1; ok += canon(order) in reps
print(f'q={q} n={n}: {ok}/{tot} lexicographic orders are among the enumerated (rule) orbits')
