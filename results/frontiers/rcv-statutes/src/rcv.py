"""
Parameterised single-winner RCV (IRV) tabulator used to compare statutory readings.

A ballot is a tuple of ranks; a rank is a tuple of candidate ids (() = blank rank,
(a,) = single mark, (a,b) = overvote).  A profile is a tuple of (count, ballot).

Every tabulation returns the SET of winners that the procedure permits when every
tie that the text sends to "lot" is allowed to go either way.  A reading R1 and a
reading R2 of the same text "determine different winners" on a profile P when
winners(R1,P) and winners(R2,P) are disjoint (strong) or merely different (weak).

Rule parameters (dict `r`):
  ballot   : how a ballot is read in a round
     'state'      statutory definition re-evaluated from scratch every round
                  (Maine 723-A(2), Hawaii 11-100(b)(2): "In each round ... each continuing
                  ballot counts as one vote for its highest-ranked continuing candidate")
     'stop'       same inactivity condition, but once inactive the ballot stays inactive
                  ("no longer tabulated"; Horowitz's Stop)
     'truncate'   an overvote invalidates that rank and every later rank
                  (Maine rule 535 s.4(2)(B)(1); RCTab overvoteRule=exhaustImmediately)
     'multicont'  overvote exhausts only if >=2 *continuing* candidates sit at that rank
                  (RCTab overvoteRule=exhaustIfMultipleContinuing), sticky
     'skipov'     overvoted ranks are passed over (Minneapolis 167.60(c)(2), Portland)
  maxskip  : max number of consecutive blank ranks tolerated before the counted rank
             (1 for ME/AK/HI/RCTab maxSkippedRanksAllowed=1; None = unlimited)
  ovcount  : for 'state'/'stop': which marks make the highest continuing ranking an
             overvote: 'all' (literal: >1 candidate marked) or 'cont' (>1 continuing)
  dup      : 'first' (later repeats of a candidate are ignored) or 'mpls_all'
             (every ranking of a repeatedly ranked candidate is a "repeat candidate
             ranking" and is passed over -- literal reading of Minneapolis 167.20)
  excluded : set of candidate ids that are 'excluded' (Maine 723-A(1)(C-1))
  rule2A   : True -> Maine 723-A(2-A) overrides the exhausted-ballot definition for a
             ballot whose highest-ranked candidate is excluded
  batch    : None | 'rctab' | ('imp', reading, cmp, clause2, proviso, mode)
             reading in {'L','P'}; cmp in {'le','lt'}; mode in {'with_last','instead'}
  stop     : 'final2' (ME/AK/HI/NYC) | 'majority' (majority of continuing ballots)
"""
from itertools import product
from functools import lru_cache

BLANK = ()


def norm_ballot(b, r):
    """Apply duplicate handling that is independent of the round."""
    dup = r.get('dup', 'first')
    if dup == 'first':
        return b
    if dup == 'mpls_all':
        cnt = {}
        for rk in b:
            for c in rk:
                cnt[c] = cnt.get(c, 0) + 1
        # every ranking of a repeated candidate is a 'repeat candidate ranking':
        # mark such a rank with the sentinel 'R' (passed over, not blank)
        out = []
        for rk in b:
            if len(rk) == 1 and cnt[rk[0]] > 1:
                out.append(('R',))
            else:
                out.append(rk)
        return tuple(out)
    raise ValueError(dup)


def read_ballot(b, cont, r, alive=True):
    """Return (candidate or None, still_alive) for ballot b given continuing set cont."""
    if not alive:
        return None, False
    mode = r['ballot']
    maxskip = r.get('maxskip', 1)
    excl = r.get('excluded', frozenset())
    b = norm_ballot(b, r)

    if r.get('rule2A') and excl:
        # 723-A(2-A): if the highest-ranked candidate is excluded, the ballot "must be
        # counted for the next-highest-ranked continuing candidate" (skips ignored).
        marked = [rk for rk in b if rk and rk != ('R',)]
        if marked and len(marked[0]) == 1 and marked[0][0] in excl:
            for rk in marked[1:]:
                cs = [c for c in rk if c in cont]
                if len(rk) == 1 and cs:
                    return cs[0], True
                if len(rk) > 1 and any(c in cont for c in rk):
                    return None, False  # overvote: still inactive
            return None, False

    if mode in ('state', 'stop'):
        # highest continuing ranking = first rank containing a continuing candidate
        h = None
        for i, rk in enumerate(b):
            if any(c in cont for c in rk if c != 'R'):
                h = i
                break
        if h is None:
            return None, False
        if maxskip is not None:
            run = 0
            for rk in b[:h]:
                if rk == BLANK:
                    run += 1
                    if run > maxskip:
                        return None, False
                else:
                    run = 0
        rk = b[h]
        if r.get('ovcount', 'all') == 'all':
            over = len(rk) > 1
        else:
            over = sum(1 for c in rk if c in cont) > 1
        if over:
            return None, (mode == 'state')  # 'state' may revive later; 'stop' never
        return [c for c in rk if c in cont][0], True

    # scanning modes
    run = 0
    for rk in b:
        if rk == BLANK:
            run += 1
            continue
        if maxskip is not None and run > maxskip:
            return None, False
        run = 0
        if rk == ('R',):
            continue
        if len(rk) > 1:
            if mode == 'truncate':
                return None, False
            if mode == 'skipov':
                continue
            if mode == 'multicont':
                cs = [c for c in rk if c in cont]
                if len(cs) > 1:
                    return None, False
                if len(cs) == 1:
                    return cs[0], True
                continue
        c = rk[0]
        if c in cont:
            return c, True
    return None, False


def tally(profile, cont, r, alive):
    t = {c: 0 for c in cont}
    newalive = []
    cur = []
    for (n, b), a in zip(profile, alive):
        c, a2 = read_ballot(b, cont, r, a)
        if r['ballot'] in ('stop', 'truncate', 'multicont', 'skipov') and c is None:
            a2 = False
        newalive.append(a2)
        cur.append(c)
        if c is not None:
            t[c] += n
    return t, tuple(newalive), cur


def impossible_set(t, cont, profile, cur, r, spec):
    """'Mathematically impossible to be elected' (NYC 1057-g(a), HRS 11-100(e),
    Minneapolis 167.20, former Maine 723-A(1)(G))."""
    _, reading, cmp, clause2 = spec[:4]
    imp1 = set()
    for i in cont:
        higher = [t[j] for j in cont if t[j] > t[i]]
        if not higher:
            continue
        nxt = min(higher)
        low = [j for j in cont if j != i and t[j] <= t[i]]
        if reading == 'L':
            pot = sum(t[j] for j in low)
        else:  # 'P': only ballots currently counting for a lower/equal candidate that rank i
            pot = 0
            for (n, b), c in zip(profile, cur):
                if c in low:
                    # does the ballot rank i anywhere below its current recipient?
                    seen = False
                    for rk in b:
                        if c in rk:
                            seen = True
                            continue
                        if seen and i in rk:
                            pot += n
                            break
        tot = t[i] + pot
        if (cmp == 'le' and tot <= nxt) or (cmp == 'lt' and tot < nxt):
            imp1.add(i)
    imp = set(imp1)
    if clause2 and imp1:
        m = max(t[i] for i in imp1)
        imp |= {j for j in cont if t[j] < m}
    return imp


def rctab_batch(t, cont):
    groups = sorted(set(t[c] for c in cont))
    running = 0
    seen = []
    elim = set()
    for v in groups:
        if running < v:
            elim |= set(seen)
        cs = [c for c in cont if t[c] == v]
        running += v * len(cs)
        seen += cs
    return elim if len(elim) > 1 else set()


def winners(profile, cands, r):
    """Set of permitted winners (lot ties branch)."""
    profile = tuple(profile)
    excl = r.get('excluded', frozenset())
    cont0 = frozenset(c for c in cands if c not in excl)
    res = set()

    @lru_cache(maxsize=None)
    def go(cont, alive):
        t, alive2, cur = tally(profile, cont, r, alive)
        if r.get('stop', 'final2') == 'majority':
            tot = sum(t.values())
            for c in cont:
                if 2 * t[c] > tot:
                    return frozenset([c])
            if len(cont) == 1:
                return frozenset(cont)
        if len(cont) <= 2:
            m = max(t.values())
            return frozenset(c for c in cont if t[c] == m)
        branches = []
        b = r.get('batch')
        if b == 'rctab':
            e = rctab_batch(t, cont)
            if e and len(cont) - len(e) >= 1:
                branches.append(frozenset(e))
        elif b and b[0] == 'imp':
            imp = impossible_set(t, cont, profile, cur, r, b)
            mode = b[5] if len(b) > 5 else 'instead'
            proviso = b[4]
            if mode == 'with_last':
                # NYC: last place eliminated, plus batch of all 'impossible' candidates,
                # unless that would leave only one continuing candidate
                m = min(t[c] for c in cont)
                for l in [c for c in cont if t[c] == m]:
                    e = {l} | imp
                    if proviso and len(cont) - len(e) < 2:
                        e = {l}
                    branches.append(frozenset(e))
            elif mode == 'instead':  # Hawaii/Maine-rule: batch if >=2 impossible
                if len(imp) >= 2 and len(cont) - len(imp) >= 1:
                    branches.append(frozenset(imp))
            elif mode == 'mpls':  # Minneapolis: any impossible -> defeat them all
                if imp and len(cont) - len(imp) >= 1:
                    branches.append(frozenset(imp))
        if not branches:
            m = min(t[c] for c in cont)
            branches = [frozenset([c]) for c in cont if t[c] == m]
        out = set()
        for e in branches:
            out |= go(cont - e, alive2)
        return frozenset(out)

    alive0 = tuple(True for _ in profile)
    return go(cont0, alive0)


def trace(profile, cands, r, names='ABCDEFGH'):
    """Human-readable round-by-round trace of the FIRST branch (for write-ups)."""
    profile = tuple(profile)
    excl = r.get('excluded', frozenset())
    cont = frozenset(c for c in cands if c not in excl)
    alive = tuple(True for _ in profile)
    lines = []
    rnd = 1
    while True:
        t, alive, cur = tally(profile, cont, r, alive)
        ex = sum(n for (n, b), c in zip(profile, cur) if c is None)
        lines.append(f"R{rnd}: " + ", ".join(f"{names[c]}={t[c]}" for c in sorted(cont)) + f", inactive={ex}")
        if r.get('stop', 'final2') == 'majority':
            tot = sum(t.values())
            w = [c for c in cont if 2 * t[c] > tot]
            if w:
                lines.append(f"winner {names[w[0]]}")
                break
        if len(cont) <= 2:
            m = max(t.values())
            lines.append("winner " + "/".join(names[c] for c in sorted(cont) if t[c] == m))
            break
        b = r.get('batch')
        e = set()
        if b == 'rctab':
            e = rctab_batch(t, cont)
        elif b and b[0] == 'imp':
            imp = impossible_set(t, cont, profile, cur, r, b)
            mode = b[5] if len(b) > 5 else 'instead'
            if mode == 'with_last':
                m = min(t[c] for c in cont)
                l = min(c for c in cont if t[c] == m)
                e = {l} | imp
                if b[4] and len(cont) - len(e) < 2:
                    e = {l}
            elif mode == 'instead' and len(imp) >= 2:
                e = imp
            elif mode == 'mpls' and imp:
                e = imp
        if not e:
            m = min(t[c] for c in cont)
            e = {min(c for c in cont if t[c] == m)}
        lines.append("eliminate " + ",".join(names[c] for c in sorted(e)))
        cont = cont - frozenset(e)
        rnd += 1
    return lines


def show_ballot(b, names='ABCDEFGHX'):
    out = []
    for rk in b:
        if rk == ():
            out.append('_')
        elif len(rk) == 1:
            out.append(names[rk[0]] if isinstance(rk[0], int) else str(rk[0]))
        else:
            out.append('{' + ''.join(names[c] for c in rk) + '}')
    return ' > '.join(out)


def tie_free(profile, cands, r):
    """True iff no branch of the tabulation ever meets a tie that would go to lot
    (tie for last place when a single elimination is needed, or tie in the final round)."""
    profile = tuple(profile)
    excl = r.get('excluded', frozenset())
    cont0 = frozenset(c for c in cands if c not in excl)

    def go(cont, alive):
        t, alive2, cur = tally(profile, cont, r, alive)
        if r.get('stop', 'final2') == 'majority':
            tot = sum(t.values())
            if any(2 * t[c] > tot for c in cont):
                return True
        if len(cont) <= 2:
            m = max(t.values())
            return sum(1 for c in cont if t[c] == m) == 1
        b = r.get('batch')
        e = set()
        if b == 'rctab':
            e = rctab_batch(t, cont)
        elif b and b[0] == 'imp':
            imp = impossible_set(t, cont, profile, cur, r, b)
            mode = b[5] if len(b) > 5 else 'instead'
            if mode == 'with_last':
                m = min(t[c] for c in cont)
                ls = [c for c in cont if t[c] == m]
                if len(ls) > 1 and not set(ls) <= imp:
                    return False
                e = set(ls[:1]) | imp
                if b[4] and len(cont) - len(e) < 2:
                    if len(ls) > 1:
                        return False
                    e = set(ls[:1])
            elif mode == 'instead' and len(imp) >= 2:
                e = imp
            elif mode == 'mpls' and imp:
                e = imp
        if not e:
            m = min(t[c] for c in cont)
            ls = [c for c in cont if t[c] == m]
            if len(ls) > 1:
                return False
            e = set(ls)
        return go(cont - frozenset(e), alive2)

    return go(cont0, tuple(True for _ in profile))
