"""The 'Earthquake Location Condition' boundary rule (Chile 2023 PT-13/14; Mexico 2024 PT-17), formalised.

  "the Location of any Earthquake must be on or within the boundary of an Earthquake Box Location
   (excluding on the northernmost latitude and easternmost longitude boundary of such Earthquake Box
   Location); provided, that if there is no other Earthquake Box Location contiguous to the northernmost
   latitudinal or easternmost longitudinal boundary, as applicable, of any Earthquake Box Location, then
   such northernmost latitudinal or easternmost longitudinal boundary, as applicable, will be considered
   part of such Earthquake Box Location and will not be excluded; provided further that if through the
   application of the proviso above, the Location of the Earthquake could fall in two different Earthquake
   Box Locations, the easternmost longitudinal boundary of the relevant Earthquake Box Locations will be
   excluded."

Boxes are closed axis-parallel rectangles (s, n, w, e) in degrees (lat south/north, lon west/east).
Three readings of "contiguous to the northernmost [easternmost] boundary":
  ANY   - some other box's southern [western] edge overlaps it in a segment of positive length;
  FULL  - the boundary is entirely covered by other boxes' southern [western] edges;
  POINT - (pointwise) the point itself lies on the southern [western] edge of some other box.
The "provided further" step: if >= 2 boxes claim the point, drop the claims of those boxes whose
eastern boundary contains the point.
"""
from fractions import Fraction as F
import itertools, json, os


def contains(b, p):
    s, n, w, e = b
    return s <= p[0] <= n and w <= p[1] <= e


def overlap_len(a0, a1, b0, b1):
    return max(F(0), min(a1, b1) - max(a0, b0))


def covered(seg0, seg1, intervals):
    """Is [seg0, seg1] covered by the union of the intervals?"""
    x = seg0
    for a, b in sorted(intervals):
        if a > x:
            break
        x = max(x, b)
        if x >= seg1:
            return True
    return x >= seg1


def north_contig(boxes, i, p, reading):
    s, n, w, e = boxes[i]
    others = [b for j, b in enumerate(boxes) if j != i]
    if reading == 'POINT':   # p lies on the southern edge of another box
        return any(b[0] == p[0] and b[2] <= p[1] <= b[3] for b in others)
    nb = [(b[2], b[3]) for b in others if b[0] == n and overlap_len(b[2], b[3], w, e) > 0]
    if reading == 'ANY':
        return bool(nb)
    return covered(w, e, nb)


def east_contig(boxes, i, p, reading):
    s, n, w, e = boxes[i]
    others = [b for j, b in enumerate(boxes) if j != i]
    if reading == 'POINT':   # p lies on the western edge of another box
        return any(b[2] == p[1] and b[0] <= p[0] <= b[1] for b in others)
    eb = [(b[0], b[1]) for b in others if b[2] == e and overlap_len(b[0], b[1], s, n) > 0]
    if reading == 'ANY':
        return bool(eb)
    return covered(s, n, eb)


def claims(boxes, p, reading):
    out = []
    for i, b in enumerate(boxes):
        if not contains(b, p):
            continue
        s, n, w, e = b
        if p[0] == n and north_contig(boxes, i, p, reading):
            continue
        if p[1] == e and east_contig(boxes, i, p, reading):
            continue
        out.append(i)
    if len(out) >= 2:
        out = [i for i in out if p[1] != boxes[i][3]]
    return out


def probe_points(boxes):
    xs = sorted({v for b in boxes for v in (b[2], b[3])})
    ys = sorted({v for b in boxes for v in (b[0], b[1])})
    xs2 = sorted(set(xs) | {(a + b) / 2 for a, b in zip(xs, xs[1:])})
    ys2 = sorted(set(ys) | {(a + b) / 2 for a, b in zip(ys, ys[1:])})
    return [(y, x) for y in ys2 for x in xs2]


def audit(boxes, readings=('ANY', 'FULL', 'POINT')):
    bad = []
    for p in probe_points(boxes):
        if not any(contains(b, p) for b in boxes):
            continue
        res = {r: claims(boxes, p, r) for r in readings}
        if any(len(v) != 1 for v in res.values()) or len({tuple(v) for v in res.values()}) > 1:
            bad.append((p, res))
    return bad


def uniform_grid_exhaustive(k=3):
    """All non-empty subsets of a k x k grid of unit cells: does every reading give exactly one box?"""
    cells = [(F(r), F(r + 1), F(c), F(c + 1)) for r in range(k) for c in range(k)]
    worst = []
    for mask in range(1, 1 << len(cells)):
        boxes = [cells[i] for i in range(len(cells)) if mask >> i & 1]
        b = audit(boxes)
        if b:
            worst.append((mask, b[:3]))
    return worst


def main():
    out = {}
    w = uniform_grid_exhaustive(3)
    out['uniform_3x3_subsets_tested'] = (1 << 9) - 1
    out['uniform_3x3_failures'] = len(w)
    print('uniform 3x3 grid, all 511 layouts: layouts with a non-unique or reading-dependent point:', len(w))
    for mask, b in w[:5]:
        print('  mask', mask, [(tuple(map(str, p)), r) for p, r in b])
    # Mixed-resolution layouts (1-degree and 0.5-degree boxes, as in Chile 2023).
    h = F(1, 2)
    A = (F(0), F(1), F(0), F(1))                     # coarse box
    C_half = (F(1), F(3, 2), F(0), h)                # fine box over the WEST half of A's north edge only
    E_half = (F(0), h, F(1), F(3, 2))                # fine box over the SOUTH half of A's east edge only
    cases = {
        'partial_north': [A, C_half],
        'partial_east': [A, E_half],
        'full_north': [A, C_half, (F(1), F(3, 2), h, F(1))],
    }
    out['mixed'] = {}
    for name, boxes in cases.items():
        b = audit(boxes)
        out['mixed'][name] = [dict(point=(str(p[0]), str(p[1])), claims=r) for p, r in b]
        print(name, [(tuple(map(str, p)), r) for p, r in b])
    os.makedirs('results', exist_ok=True)
    json.dump(out, open('results/boxrule.json', 'w'), indent=1)


if __name__ == '__main__':
    main()


def quadtree_exhaustive(k=3):
    """k x k coarse cells, each absent / one 1x1 box / four complete 1/2 x 1/2 boxes (as in Chile 2023)."""
    h = F(1, 2)
    fails = {'ANY': 0, 'FULL': 0, 'POINT': 0}
    n = 0
    for states in itertools.product((0, 1, 2), repeat=k * k):
        boxes = []
        for idx, st in enumerate(states):
            r, c = divmod(idx, k)
            if st == 1:
                boxes.append((F(r), F(r + 1), F(c), F(c + 1)))
            elif st == 2:
                for dr in (0, h):
                    for dc in (0, h):
                        boxes.append((r + dr, r + dr + h, c + dc, c + dc + h))
        if not boxes:
            continue
        n += 1
        pts = probe_points(boxes)
        for rd in fails:
            if any(any(contains(b, p) for b in boxes) and len(claims(boxes, p, rd)) != 1 for p in pts):
                fails[rd] += 1
    return n, fails


if __name__ == '__main__' and os.environ.get('QUADTREE'):
    print('quadtree-aligned mixed layouts (3x3 coarse):', quadtree_exhaustive(3))
