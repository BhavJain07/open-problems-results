import random, sys
from itertools import combinations
n, m, iters, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
rng = random.Random(seed)
T = list(combinations(range(n), 3)); idx = {t: i for i, t in enumerate(T)}
Q = [[idx[c] for c in combinations(q, 3)] for q in combinations(range(n), 4)]
inq = [[] for _ in T]
for qi, q in enumerate(Q):
    for e in q: inq[e].append(qi)
best_overall = 10**9
for rep in range(20):
    G = [0]*len(T)
    for e in rng.sample(range(len(T)), m): G[e] = 1
    cnt = [sum(G[e] for e in q) for q in Q]
    k4 = sum(1 for c in cnt if c == 4)
    best = k4
    temp = 1.0
    for it in range(iters):
        a = rng.choice([e for e in range(len(T)) if G[e]]) if True else 0
        b = rng.choice([e for e in range(len(T)) if not G[e]])
        # delta: remove a, add b
        d = 0
        for qi in inq[a]:
            if cnt[qi] == 4: d -= 1
        for qi in inq[b]:
            c = cnt[qi] - (1 if qi in inq[a] and False else 0)
        # recompute properly
        for qi in inq[a]: cnt[qi] -= 1
        G[a] = 0
        d2 = sum(1 for qi in inq[b] if cnt[qi] == 3)
        delta = d + d2
        if delta <= 0 or rng.random() < pow(2.718, -delta / temp):
            for qi in inq[b]: cnt[qi] += 1
            G[b] = 1; k4 += delta
            best = min(best, k4)
        else:
            for qi in inq[a]: cnt[qi] += 1
            G[a] = 1
        temp = max(0.05, 1.0 * (1 - it / iters))
    best_overall = min(best_overall, best)
print(n, m, 'min k4 found', best_overall)
