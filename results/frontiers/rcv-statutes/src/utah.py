"""Utah Code 20A-4-603 (Municipal Alternative Voting Methods Pilot Project, version
effective 5/7/2025): at-large multi-seat counting under subsections (7)-(8), and the
majority denominator in (1)-(2).

Ballot reading: 20A-4-603(3)-(4): two or more consecutive skipped numbers invalidate,
an equal rank for more than one candidate invalidates that and later phases
(-> rcv.read_ballot with ballot='truncate', maxskip=1).

Multi-seat readings of (7)(b) "repeating the process ... for all candidates that are
not declared elected" together with (8) "add to the ranking totals the next valid
preference vote of each voter whose ranking was counted for a candidate already
declared elected":
  'restart'  : each pass is a fresh IRV among all not-yet-elected candidates
               (RCTab winnerElectionMode = multiPassIrv)
  'continue' : the next pass continues from the state at which the previous winner was
               declared: candidates already excluded stay excluded and only the winner's
               ballots move to their next valid preference.
Denominator readings of "more than 50% of the valid rankings counted":
  'continuing': rankings currently counted for remaining candidates
  'all'       : every valid ranking counted so far (= every ballot with a valid first
                preference); a ballot whose candidate was excluded stays 'counted'.
Lot: all branches are explored; result = set of possible winner-sets (or 'NONE').
"""
from rcv import read_ballot

R = dict(ballot='truncate', maxskip=1)


def tallies(profile, cont):
    t = {c: 0 for c in cont}
    for n, b in profile:
        c, _ = read_ballot(b, cont, R)
        if c is not None:
            t[c] += n
    return t


def first_valid(profile, cands):
    return sum(n for n, b in profile if read_ballot(b, frozenset(cands), R)[0] is not None)


def irv_pass(profile, cont, denom_mode, total_first):
    """One IRV pass; returns set of (winner, remaining_continuing_at_election) or 'NONE'."""
    out = set()

    def go(cont):
        t = tallies(profile, cont)
        tot = sum(t.values()) if denom_mode == 'continuing' else total_first
        w = [c for c in cont if 2 * t[c] > tot]
        if w:
            out.add((w[0], cont))
            return
        if len(cont) <= 1:
            out.add(('NONE', cont))
            return
        m = min(t.values())
        for c in [c for c in cont if t[c] == m]:
            go(cont - {c})

    go(frozenset(cont))
    return out


def utah_multi(profile, cands, seats, mode, denom_mode='continuing'):
    results = set()
    total_first = first_valid(profile, cands)

    def go(elected, cont):
        if len(elected) == seats:
            results.add(frozenset(elected))
            return
        if mode == 'restart':
            cont = frozenset(c for c in cands if c not in elected)
        if not cont:
            results.add(frozenset(elected) | {'NONE'})
            return
        for w, rem in irv_pass(profile, cont, denom_mode, total_first):
            if w == 'NONE':
                results.add(frozenset(elected) | {'NONE'})
                continue
            go(elected | {w}, rem - {w})

    go(frozenset(), frozenset(cands))
    return results


if __name__ == '__main__':
    import random
    from itertools import permutations
    from rcv import show_ballot
    N = 'ABCDE'
    rng = random.Random(3)
    n = 4
    U = [tuple((c,) for c in p) for k in (1, 2, 3) for p in permutations(range(n), k)]
    best = None
    for _ in range(200000):
        k = rng.randint(2, 4)
        prof = tuple((rng.randint(1, 5), b) for b in rng.sample(U, k))
        a = utah_multi(prof, range(n), 2, 'restart')
        b = utah_multi(prof, range(n), 2, 'continue')
        if len(a) == 1 and len(b) == 1 and a != b:
            tot = sum(x for x, _ in prof)
            if best is None or tot < best[0]:
                best = (tot, prof, a, b)
    tot, prof, a, b = best
    print("Utah (7)-(8) restart vs continue, 2 seats, total", tot)
    for m, bb in prof:
        print(f"  {m} x {show_ballot(bb, N)}")
    print("  restart :", [sorted(N[c] for c in s) for s in a])
    print("  continue:", [sorted(N[c] for c in s) for s in b])
    # denominator
    prof = ((4, ((0,),)), (3, ((1,),)), (2, ((2,),)))
    print("Utah (1)-(2) denominator, profile 4xA 3xB 2xC:")
    print("  continuing:", utah_multi(prof, range(3), 1, 'restart', 'continuing'))
    print("  all       :", utah_multi(prof, range(3), 1, 'restart', 'all'))
