"""Witness search by one or two guillotine cuts: pieces are packed by tilebb (SAT side only).
usage: witness_guillotine.py L W l w target"""
import os, subprocess, sys
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
L, W, l, w, T = map(int, sys.argv[1:6])
NL = sys.argv[6] if len(sys.argv) > 6 else "1000000"


def conic(D):
    return sorted({a * l + b * w for a in range(D // l + 1) for b in range((D - a * l) // w + 1)})


@lru_cache(None)
def best(a, b):
    """(count, rects) of a packing of an a x b piece found by tilebb with small node limits."""
    if a < min(l, w) or b < min(l, w):
        return (0, ())
    n = (a * b) // (l * w)
    while n > 0:
        p = subprocess.run(["nice", "-n", "10", os.path.join(ROOT, "bin", "tilebb"), str(a), str(b), str(l), str(w), str(n), "18", NL],
                           capture_output=True, text=True)
        ls = p.stdout.split("\n")
        if ls[0].startswith("SAT"):
            k = int(ls[1].split()[1])
            return (k, tuple(tuple(map(int, s.split())) for s in ls[2:2 + k]))
        n -= 1
    return (0, ())


def shift(rects, dx, dy):
    return [(x + dx, y + dy, u, v) for (x, y, u, v) in rects]


def two(a, b):
    """best over a single vertical or horizontal cut of an a x b piece (and no cut)."""
    cand = [(best(a, b)[0], list(best(a, b)[1]))]
    for c in conic(a):
        if 0 < c <= a // 2 + 1 and c < a:
            n1, r1 = best(c, b); n2, r2 = best(a - c, b)
            cand.append((n1 + n2, list(r1) + shift(r2, c, 0)))
    for c in conic(b):
        if 0 < c <= b // 2 + 1 and c < b:
            n1, r1 = best(a, c); n2, r2 = best(a, b - c)
            cand.append((n1 + n2, list(r1) + shift(r2, 0, c)))
    return max(cand, key=lambda t: t[0])


n, rects = two(L, W)
print("one-cut best", n, flush=True)
if n < T:  # second level: cut, then each side gets its own best single cut
    for c in conic(L):
        if 0 < c < L:
            n1, r1 = two(c, W); n2, r2 = two(L - c, W)
            if n1 + n2 > n: n, rects = n1 + n2, r1 + shift(r2, c, 0)
            if n >= T: break
    if n < T:
        for c in conic(W):
            if 0 < c < W:
                n1, r1 = two(L, c); n2, r2 = two(L, W - c)
                if n1 + n2 > n: n, rects = n1 + n2, r1 + shift(r2, 0, c)
                if n >= T: break
print("RESULT", n, T)
if n >= T:
    sys.path.insert(0, HERE)
    from plp import check_packing
    assert check_packing(L, W, l, w, rects) == n
    with open(os.path.join(ROOT, "witnesses", f"{L}_{W}_{l}_{w}.txt"), "w") as fw:
        fw.write(f"# {n} boxes {l}x{w} in {L}x{W}; lines: x y dx dy (lower-left corner, extents)\n")
        fw.writelines(f"{a} {b} {c} {d}\n" for (a, b, c, d) in rects)
    print("WITNESS written")
