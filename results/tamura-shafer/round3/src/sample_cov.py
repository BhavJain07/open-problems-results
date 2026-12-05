# Coverage estimates for |S^2|=3 (values 1=p, 2=q) on random labelled tables with |A|=a.
import random
def classes(M, a):
    sup = [tuple(M[i][j] != 0 for j in range(a)) + tuple(M[j][i] != 0 for j in range(a)) for i in range(a)]
    full = [tuple(M[i]) + tuple(M[j][i] for j in range(a)) for i in range(a)]
    return sup, full
def nc(M, a, c):   # every row and column: all entries (nonzero) == c, or count(c) <= 1
    other = 3 - c
    for i in range(a):
        for line in (M[i], [M[j][i] for j in range(a)]):
            if line.count(c) >= 2 and line.count(other) >= 1: return False
    return True
def sample(a, trials, seed=7):
    rnd = random.Random(seed); ok = 0; cnt = dict(twin=0, split=0, ncany=0, bad=0, mono=0)
    while ok < trials:
        M = [[rnd.randrange(3) for _ in range(a)] for _ in range(a)]
        vals = {v for r in M for v in r if v}
        if len(vals) != 2: continue
        if any(all(M[i][j] == 0 and M[j][i] == 0 for j in range(a)) for i in range(a)): continue
        ok += 1
        sup, full = classes(M, a)
        tw = len(set(sup)) < a
        split = any(sup[i] == sup[j] and full[i] != full[j] for i in range(a) for j in range(i+1, a))
        ncp, ncq = nc(M, a, 1), nc(M, a, 2)
        cnt['twin'] += tw; cnt['split'] += split; cnt['ncany'] += (ncp or ncq); cnt['bad'] += split and (ncp or ncq)
    return {k: v / trials for k, v in cnt.items()}
for a in (3, 4, 5):
    print(a, sample(a, 200000))
