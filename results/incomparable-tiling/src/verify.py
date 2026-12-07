#!/usr/bin/env python3
"""Independent certificate checker for incomparable tilings (2-D and 3-D).

Input lines (from inc2/inc3 output, or hand written):
  2-D:  SOLUTION n=.. k=.. #..: (x,y;w,h) (x,y;w,h) ...
  3-D:  SOLUTION #.. (k tiles): [x,y,z;dx,dy,dz](..) ...
Usage: verify.py 2 n FILE     or     verify.py 3 W H D FILE
Checks: every tile inside the container, cells covered exactly once, at
least two tiles, and no tile fits inside another with sides parallel
(tested over all axis permutations, from the definition).
"""
import itertools
import re
import sys


def fits(p, q):
    return any(all(a <= b for a, b in zip(perm, q)) for perm in itertools.permutations(p))


def check(dims, boxes):
    cont = tuple(dims)
    cells = {}
    for b in boxes:
        pos, size = b[: len(dims)], b[len(dims):]
        assert all(s >= 1 for s in size), b
        assert all(p >= 0 and p + s <= c for p, s, c in zip(pos, size, cont)), ("outside", b)
        for cell in itertools.product(*[range(p, p + s) for p, s in zip(pos, size)]):
            assert cell not in cells, ("overlap", cell)
            cells[cell] = b
    vol = 1
    for c in cont:
        vol *= c
    assert len(cells) == vol, ("not covered", len(cells), vol)
    assert len(boxes) >= 2
    sizes = [tuple(b[len(dims):]) for b in boxes]
    for i, j in itertools.combinations(range(len(sizes)), 2):
        assert not fits(sizes[i], sizes[j]) and not fits(sizes[j], sizes[i]), ("comparable", sizes[i], sizes[j])
    return sorted(tuple(sorted(s)) for s in sizes)


def main():
    d = int(sys.argv[1])
    if d == 2:
        n = int(sys.argv[2]); dims = (n, n); fn = sys.argv[3]
        pat = re.compile(r"\((\d+),(\d+);(\d+),(\d+)\)")
    else:
        dims = tuple(int(a) for a in sys.argv[2:5]); fn = sys.argv[5]
        pat = re.compile(r"\[(\d+),(\d+),(\d+);(\d+),(\d+),(\d+)\]")
    ok = 0
    for line in open(fn):
        if not line.startswith("SOLUTION"):
            continue
        if d == 2:
            m = re.search(r"n=(\d+)", line)
            if m and int(m.group(1)) != dims[0]:
                continue
        boxes = [tuple(int(v) for v in t) for t in pat.findall(line)]
        types = check(dims, boxes)
        ok += 1
        print("VALID", dims, len(boxes), "tiles:", " ".join("x".join(map(str, t)) for t in types))
    print("checked", ok, "tilings")
    if ok == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
