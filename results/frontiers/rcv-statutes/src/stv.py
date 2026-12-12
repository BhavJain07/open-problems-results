"""Multi-winner STV variants (4-decimal truncated fractional transfers).

'simul' : Portland City Code 2.08.030(C)(2) and RCTab winnerElectionMode
          multiWinnerAllowMultipleWinnersPerRound: every active candidate at or above
          the threshold is elected in the same round; their surpluses move
          simultaneously and skip every elected candidate.
'one'   : Minneapolis 167.70(c)(1)d: only "the candidate with the largest surplus is
          declared elected and that candidate's surplus is transferred"; other
          candidates above threshold remain continuing (and may receive transfers).
Threshold: floor(first-round votes / (seats+1)) + 1 (both texts).
Surplus fraction trunc4((V-T)/V); new transfer value trunc4(tv*f) (both texts).
'exact' arithmetic variant uses Fractions without truncation.
Lot ties branch.  Ballots: tuples of single-candidate ranks (no overvotes/skips).
"""
from fractions import Fraction as F

Q = F(1, 10000)


def trunc(x, exact):
    if exact:
        return x
    return F(int(x / Q), 1) * Q  # x >= 0


def nxt(b, active):
    for rk in b:
        if rk[0] in active:
            return rk[0]
    return None


def stv(profile, cands, seats, mode, exact=False):
    groups0 = tuple((n, b, F(1), nxt(b, set(cands))) for n, b in profile)
    total = sum(n for n, b, v, c in groups0 if c is not None)
    T = F(total // (seats + 1) + 1)
    out = set()

    def tal(groups, active):
        t = {c: F(0) for c in active}
        for n, b, v, c in groups:
            if c in t:
                t[c] += n * v
        return t

    def go(groups, active, elected):
        if len(elected) == seats:
            out.add(frozenset(elected)); return
        if len(elected) + len(active) <= seats:
            out.add(frozenset(elected | active)); return
        t = tal(groups, active)
        over = [c for c in active if t[c] >= T]
        if mode == 'mpls':
            # 167.70(c)(1)a: done if exactly `seats` candidates are at/above threshold
            if len(over) + len(elected) == seats:
                out.add(frozenset(elected | set(over))); return
            # (c)(1)c: defeat every candidate for whom election is 'mathematically
            # impossible' (167.20, aggregate reading): own total + all votes of candidates
            # with fewer or tied votes + all surplus votes < next higher current total;
            # clause (2): anyone below such a candidate.
            surplus = sum(t[c] - T for c in over)
            imp1 = set()
            for i in active:
                hi = [t[j] for j in active if t[j] > t[i]]
                if not hi:
                    continue
                pot = sum(t[j] for j in active if j != i and t[j] <= t[i]) + surplus
                if t[i] + pot < min(hi):
                    imp1.add(i)
            imp = set(imp1)
            if imp1:
                mx = max(t[i] for i in imp1)
                imp |= {j for j in active if t[j] < mx}
            if imp:
                na = active - imp
                if len(elected) + len(na) < seats and not over:
                    pass
                ng = tuple((n, b, v, nxt(b, na) if c in imp else c) for n, b, v, c in groups)
                if len(elected) + len(na) < seats:
                    out.add(frozenset(elected | na) | {'UNDERFILL'}); return
                go(ng, na, elected); return
            mode_ = 'one'
        else:
            mode_ = mode
        if mode_ == 'one' and over:
            # 167.70(c)(1)a: number of candidates at/above threshold (elected ones hold T)
            if len(over) + len(elected) == seats:
                out.add(frozenset(elected | set(over))); return
            m = max(t[c] - T for c in over)
            for x in [c for c in over if t[c] - T == m]:
                g2, a2, e2 = transfer(groups, active, elected, t, [x])
                # other above-threshold candidates stay continuing ('one' semantics)
                go(g2, a2, e2)
            return
        if mode_ == 'simul' and over:
            go(*transfer(groups, active, elected, t, over))
            return
        m = min(t.values())
        for x in [c for c in active if t[c] == m]:
            na = active - {x}
            ng = tuple((n, b, v, nxt(b, na) if c == x else c) for n, b, v, c in groups)
            go(ng, na, elected)

    def transfer(groups, active, elected, t, xs):
        na = active - set(xs)
        ne = elected | set(xs)
        fr = {x: trunc((t[x] - T) / t[x], exact) for x in xs}
        ng = []
        for n, b, v, c in groups:
            if c in fr:
                ng.append((n, b, trunc(v * fr[c], exact), nxt(b, na)))
            else:
                ng.append((n, b, v, c))
        return tuple(ng), na, ne

    go(groups0, frozenset(cands), frozenset())
    return out


if __name__ == '__main__':
    import random, sys
    from itertools import permutations
    from rcv import show_ballot
    N = 'ABCDE'
    rng = random.Random(7)
    which = sys.argv[1] if len(sys.argv) > 1 else 'one_vs_simul'
    n, S = int(sys.argv[3]) if len(sys.argv) > 3 else 4, int(sys.argv[4]) if len(sys.argv) > 4 else 2
    U = [tuple((c,) for c in p) for k in (1, 2, 3) for p in permutations(range(n), k)]
    best = None
    for _ in range(int(sys.argv[2]) if len(sys.argv) > 2 else 50000):
        k = rng.randint(2, 5)
        prof = tuple((rng.randint(1, 9), b) for b in rng.sample(U, k))
        if which == 'one_vs_simul':
            a = stv(prof, range(n), S, 'one'); b = stv(prof, range(n), S, 'simul')
        else:
            a = stv(prof, range(n), S, 'simul', exact=False); b = stv(prof, range(n), S, 'simul', exact=True)
        if len(a) == 1 and len(b) == 1 and a != b:
            tot = sum(x for x, _ in prof)
            if best is None or tot < best[0]:
                best = (tot, prof, a, b)
    if best:
        tot, prof, a, b = best
        print(which, "total", tot)
        for m, bb in prof:
            print(f"  {m} x {show_ballot(bb, N)}")
        print("  first :", [sorted(N[c] for c in s) for s in a])
        print("  second:", [sorted(N[c] for c in s) for s in b])
    else:
        print(which, "no witness")
