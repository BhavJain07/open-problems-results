# First-principles brute force (no reduction): all labelled signed graphs on n vertices,
# canonical form = min over all n! relabellings, deck = sorted canonical forms of the n
# single-vertex switchings.  Prints #iso classes, #non-reconstructible classes.
import sys, itertools
n = int(sys.argv[1]); weak = len(sys.argv) > 2 and sys.argv[2] == 'weak'
pairs = list(itertools.combinations(range(n), 2)); P = {p: i for i, p in enumerate(pairs)}
perms = list(itertools.permutations(range(n)))
pmaps = [[P[tuple(sorted((p[a], p[b])))] for (a, b) in pairs] for p in perms]
canon = {}
def can(s):
    c = canon.get(s)
    if c is None:
        best = None
        for pm in pmaps:
            t = [0] * len(pairs)
            for i, x in enumerate(s): t[pm[i]] = x
            t = tuple(t)
            if best is None or t < best: best = t
            if weak:
                t2 = tuple(-x for x in t)
                if t2 < best: best = t2
        canon[s] = c = best
    return c
def sw(s, v):
    return tuple(-x if v in pairs[i] else x for i, x in enumerate(s))
decks = {}
for s in itertools.product((-1, 0, 1), repeat=len(pairs)):
    c = can(s)
    if c in decks: continue
    decks[c] = tuple(sorted(can(sw(s, v)) for v in range(n)))
by = {}
for c, d in decks.items(): by.setdefault(d, []).append(c)
bad = [c for d, cs in by.items() if len(cs) > 1 for c in cs]
print("n=%d weak=%s iso=%d nonrecon=%d reconstructible=%d groups=%d" % (n, weak, len(decks), len(bad), len(decks) - len(bad), sum(1 for cs in by.values() if len(cs) > 1)))
if n == 4 and not weak:
    for c in sorted(decks):
        if c not in bad: print("  reconstructible:", dict((pairs[i], x) for i, x in enumerate(c) if x))
