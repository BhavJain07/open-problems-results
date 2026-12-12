"""Search for distinguishing profiles.

usage: python3 search.py KEY [exhaustive_max_N] [random_trials]

Exhaustive phase: every multiset of N ballots (N = 1..maxN) drawn from the universe
(strict rankings of length <= 3 plus the entry's feature ballots).  Reports the
smallest N with a STRONG witness (disjoint winner sets) and, among those, the
fewest distinct ballot types.  Random phase (supports of <= 5 ballot types with
multiplicities <= 12) is used only when the exhaustive phase finds nothing.
"""
import sys, random, json, time
from itertools import permutations, combinations_with_replacement, combinations
from rcv import winners, show_ballot, trace, tie_free
REQUIRE_TIEFREE = True
from readings import READINGS, X

NAMES = 'ABCDEFGHX'


def rankings(n, L):
    out = []
    for k in range(1, L + 1):
        for p in permutations(range(n), k):
            out.append(tuple((c,) for c in p))
    return out


def feature_ballots(n, f):
    C = range(n)
    out = []
    if f == 'ov1':
        for a, b in combinations(C, 2):
            for c in C:
                if c not in (a, b):
                    out.append(((a, b), (c,)))
    elif f == 'ov2':
        for a in C:
            for b, c in combinations([x for x in C if x != a], 2):
                for d in C:
                    if d not in (a, b, c):
                        out.append(((a,), (b, c), (d,)))
    elif f == 'ov2fixed':   # by symmetry fix the overvote ballot to A > {B,C} > D
        out.append(((0,), (1, 2), (3,)))
    elif f == 'ov2ll':   # A > {B,C} > E : overvote of two weak candidates
        out.append(((0,), (1, 2), (4,)))
        out.append(((0,), (1, 4), (3,)))
    elif f == 'ov1fixed':
        out.append(((2, 3), (1,)))
    elif f == 'xskip2':
        for a in C:
            out.append(((X,), (), (), (a,)))
    elif f == 'dupbullet':
        for a in C:
            out.append(((a,), (a,), (a,)))
            for b in C:
                if b != a:
                    out.append(((a,), (a,), (b,)))
    return out


def universe(e, L=3):
    n = e['n']
    U = rankings(n, min(L, n))
    for f in e['feats']:
        U += feature_ballots(n, f)
    return U


def check(e, prof):
    cands = list(range(e['n']))
    w1 = winners(prof, cands, e['R1'])
    w2 = winners(prof, cands, e['R2'])
    return w1, w2


WEAK = False


def score(w1, w2):
    if WEAK:
        return None if w1 == w2 else (0 if len(w1) == 1 else 1)
    if w1 & w2:
        return None
    return (0 if (len(w1) == 1 and len(w2) == 1) else 1)


def exhaustive(key, maxN, L=3):
    e = READINGS[key]
    U = universe(e, L)
    feats = set()
    for f in e['feats']:
        feats |= set(feature_ballots(e['n'], f))
    t0 = time.time()
    for N in range(1, maxN + 1):
        best = None
        cnt = 0
        for ms in combinations_with_replacement(range(len(U)), N):
            if feats and not any(U[i] in feats for i in ms):
                continue
            cnt += 1
            prof = {}
            for i in ms:
                prof[U[i]] = prof.get(U[i], 0) + 1
            prof = tuple(sorted(((v, k) for k, v in prof.items()), key=lambda x: (-x[0], x[1])))
            w1, w2 = check(e, prof)
            s = score(w1, w2)
            if s is not None and REQUIRE_TIEFREE and not (tie_free(prof, list(range(e['n'])), e['R1']) and tie_free(prof, list(range(e['n'])), e['R2'])):
                s = None
            if s is not None:
                cand = (s, len(prof), prof, w1, w2)
                if best is None or cand[:2] < best[:2]:
                    best = cand
        print(f"[{key}] N={N}: {cnt} profiles checked, {time.time()-t0:.0f}s, best={best and best[:2]}", flush=True)
        if best is not None:
            return N, best
    return None


def random_search(key, trials, maxk=5, maxm=12, seed=1):
    e = READINGS[key]
    U = universe(e, 3)
    rng = random.Random(seed)
    best = None
    for _ in range(trials):
        k = rng.randint(2, maxk)
        sup = rng.sample(U, k)
        prof = tuple((rng.randint(1, maxm), b) for b in sup)
        w1, w2 = check(e, prof)
        s = score(w1, w2)
        if s is not None:
            tot = sum(n for n, _ in prof)
            cand = (s, tot, prof, w1, w2)
            if best is None or cand[:2] < best[:2]:
                best = cand
    return best


def shrink(key, prof):
    """Greedy: decrement multiplicities while the witness persists (strong, singletons kept)."""
    e = READINGS[key]
    prof = [list(x) for x in prof]
    w1, w2 = check(e, tuple(map(tuple, prof)))
    s0 = score(w1, w2)
    changed = True
    while changed:
        changed = False
        for i in range(len(prof)):
            if prof[i][0] > 0:
                prof[i][0] -= 1
                p = tuple((n, b) for n, b in prof if n > 0)
                a, b = check(e, p)
                s = score(a, b)
                if s is not None and s <= s0:
                    changed = True
                else:
                    prof[i][0] += 1
    return tuple((n, b) for n, b in prof if n > 0)


def report(key, prof):
    e = READINGS[key]
    cands = list(range(e['n']))
    w1, w2 = check(e, prof)
    print(f"== {key}: {e['juris']}")
    for n, b in prof:
        print(f"   {n:3d} x  {show_ballot(b, NAMES)}")
    print(f"   {e['L1']}: winners {sorted(NAMES[c] for c in w1)}")
    for ln in trace(prof, cands, e['R1'], NAMES):
        print('      ', ln)
    print(f"   {e['L2']}: winners {sorted(NAMES[c] for c in w2)}")
    for ln in trace(prof, cands, e['R2'], NAMES):
        print('      ', ln)


if __name__ == '__main__':
    key = sys.argv[1]
    if '--ties-ok' in sys.argv:
        REQUIRE_TIEFREE = False
        sys.argv.remove('--ties-ok')
    if '--weak' in sys.argv:
        WEAK = True
        sys.argv.remove('--weak')
    maxN = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    trials = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    import os
    r = exhaustive(key, maxN, int(os.environ.get("RCV_L", "3")))
    if r:
        N, best = r
        print(f"MINIMAL N={N} (exhaustive over universe)")
        report(key, best[2])
    elif trials:
        best = random_search(key, trials, maxm=int(os.environ.get('RCV_M', '12')))
        if best:
            p = shrink(key, best[2])
            print(f"RANDOM witness, total={sum(n for n,_ in p)} (not proven minimal)")
            report(key, p)
        else:
            print("no witness found")
