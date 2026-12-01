"""Exact model of the 5R{n}E anonymous-slip puzzle (Khovanova-Knop, arXiv 2610.33032).

Sages 0..S-1 sit in a row (a permutation `row`, row[0] = left end).
Local view of sage x: (x, L, R) where L/R is the left/right neighbour or None at an end.
A protocol maps each local view to a symbol in range(n).
Success: for every sage x and local view v, the rows compatible with v
(i.e. rows giving x the view v) produce pairwise distinct multisets of symbols.
"""
import itertools

def rows(S):
    return list(itertools.permutations(range(S)))

def view(row, x):
    S = len(row)
    p = row.index(x)
    L = row[p-1] if p > 0 else None
    R = row[p+1] if p < S-1 else None
    return (x, L, R)

def all_views(S):
    vs = sorted({view(r, x) for r in rows(S) for x in range(S)},
                key=lambda t: (t[0], -1 if t[1] is None else t[1], -1 if t[2] is None else t[2]))
    return vs

def groups(S):
    g = {}
    for r in rows(S):
        for x in range(S):
            g.setdefault(view(r, x), []).append(r)
    return g

def multiset(proto, row):
    return tuple(sorted(proto[view(row, x)] for x in range(len(row))))

def check(proto, S):
    """Return list of failures (view, row1, row2); empty iff protocol succeeds."""
    bad = []
    for v, rs in groups(S).items():
        seen = {}
        for r in rs:
            m = multiset(proto, r)
            if m in seen:
                bad.append((v, seen[m], r))
            else:
                seen[m] = r
    return bad
