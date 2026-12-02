"""Necessity test: for real pairs (G,H) with a real optimal cover D of G x H, compute the true
profile set S of H and check that it survives every pruning step of the profile search
(Good, closure fixpoint, component, zero/cap/non-domination checks, symmetric branching on the
true z_i). If any step deleted a true profile, the method would be unsound.
usage: trace.py r ntrials seed"""
import sys, random, itertools
import numpy as np
from scipy import ndimage
from prof import apsp, gamma_r, Prof
from satdom import cover_exists


def rand_conn(n, extra, rng):
    adj = [0] * n
    for v in range(1, n):
        u = rng.randrange(v)
        adj[u] |= 1 << v; adj[v] |= 1 << u
    for _ in range(extra):
        u, v = rng.sample(range(n), 2)
        adj[u] |= 1 << v; adj[v] |= 1 << u
    return adj


def cycle(n):
    return [(1 << ((v + 1) % n)) | (1 << ((v - 1) % n)) for v in range(n)]


def trace(r, G, H, rng):
    DG, DH = apsp(len(G), G), apsp(len(H), H)
    gG, gH = gamma_r(len(G), DG, r), gamma_r(len(H), DH, r)
    if gH < 2:
        return None
    K = 1
    while True:
        cent = cover_exists(r, DG, DH, K)
        if cent is not None:
            break
        K += 1
    cent = sorted(set(cent))
    K = len(cent)
    if (r + 2) ** K > 300000:
        return None
    a = [x for x, _ in cent]; b = [y for _, y in cent]
    m = gH
    pr = Prof(r, m, len(G), DG, K)
    c = r + 1
    S = {tuple(min(DH[b[i]][h], c) for i in range(K)) for h in range(len(H))}
    z = [tuple(min(DH[b[i]][b[j]], c) for j in range(K)) for i in range(K)]
    Smask = np.zeros(pr.shape, dtype=bool)
    for p in S:
        Smask[p] = True
    # fibre condition
    for g in range(len(G)):
        assert sum(1 for x in a if DG[x][g] <= r) >= m, "fibre fails"
    for sz in range(1, m):
        for I in itertools.combinations(range(K), sz):
            assert any(all(p[i] == c for i in I) for p in S), "non-domination fails"
    al = pr.good(a)
    assert (al | ~Smask).all(), "Good deletes a true profile"
    steps = 0
    while True:
        al = pr.closure(al)
        assert (al | ~Smask).all(), "closure deletes a true profile"
        lab, _ = ndimage.label(al, structure=pr.struct)
        labs = set(lab[Smask].tolist())
        assert len(labs) == 1, "S split across components"
        mask = lab == labs.pop()
        assert pr.comp_ok(mask), "component with S rejected by zero/cap/non-domination"
        counts = [int((mask & (pr.P[i] == 0)).sum()) for i in range(K)]
        multi = [i for i in range(K) if counts[i] > 1]
        if not multi:
            return (len(G), len(H), gG, gH, K, steps)
        i = min(multi, key=lambda j: counts[j])
        zz = z[i]
        new = mask.copy()
        zi = np.zeros(pr.shape, dtype=bool); zi[zz] = True
        new &= ~(pr.P[i] == 0) | zi
        for j in range(K):
            if j != i:
                new &= ~((pr.P[j] == 0) & (pr.P[i] != zz[j]))
        assert (new | ~Smask).all(), "branch on true z deletes a true profile"
        al = new
        steps += 1


if __name__ == '__main__':
    r, nt, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    rng = random.Random(seed)
    done = 0
    while done < nt:
        if rng.random() < 0.5:
            G = cycle(rng.randrange(2 * r + 2, 4 * r + 3))
        else:
            G = rand_conn(rng.randrange(4, 10), rng.randrange(0, 3), rng)
        H = rand_conn(rng.randrange(4, 11), rng.randrange(0, 3), rng)
        res = trace(r, G, H, rng)
        if res is None:
            continue
        done += 1
        print("ok |G|=%d |H|=%d gG=%d gH=%d K=gamma(GxH)=%d branch_steps=%d" % res, flush=True)
