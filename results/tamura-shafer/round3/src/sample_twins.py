# Estimate, for random labelled 3-nilpotent tables with |A|=a generators and nonzero values {1..s-1},
# the fraction having two distinct support-twins in A (same zero pattern in row and column).
import random, sys
def sample(a, s, trials, seed=1):
    rnd = random.Random(seed); tw = 0; ok = 0
    while ok < trials:
        M = [[rnd.randrange(s) for _ in range(a)] for _ in range(a)]
        vals = {v for r in M for v in r if v}
        if len(vals) != s - 1: continue
        if any(all(M[i][j] == 0 and M[j][i] == 0 for j in range(a)) for i in range(a)): continue
        ok += 1
        sup = [tuple(M[i][j] != 0 for j in range(a)) + tuple(M[j][i] != 0 for j in range(a)) for i in range(a)]
        # support twins: same row support and column support *as functions on A*; note diagonal handled by full row/col
        if len(set(sup)) < a: tw += 1
    return tw / trials
for a, s in [(5,3),(4,3),(4,4),(3,3),(3,4)]:
    print(a, s, sample(a, s, 200000))
