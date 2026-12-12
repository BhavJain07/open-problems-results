"""Exact rational planar geometry on (lat, lon) pairs, as used by the trigger definitions.

Points are (lat, lon) tuples of fractions.Fraction.  "Plate carree" geometry: a polygon edge or a
storm-track segment is the straight line between its endpoints in the (lon, lat) plane.  This is
one reading of the documents (see VARIANTS in RESULT.md); geodesic edges are treated separately.
"""
from fractions import Fraction as F


def Q(x):
    """Exact rational from a decimal string / int (never from a binary float)."""
    return F(str(x)) if not isinstance(x, F) else x


def P(lat, lon):
    return (Q(lat), Q(lon))


def orient(a, b, c):
    """Twice the signed area of triangle abc in (lon, lat) coordinates; >0 = counter-clockwise."""
    ax, ay = a[1], a[0]
    bx, by = b[1], b[0]
    cx, cy = c[1], c[0]
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def on_segment(a, b, p):
    return orient(a, b, p) == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) \
        and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def segments_intersect(a, b, c, d):
    """Closed segments ab and cd share at least one point."""
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    if ((o1 > 0 and o2 < 0) or (o1 < 0 and o2 > 0)) and ((o3 > 0 and o4 < 0) or (o3 < 0 and o4 > 0)):
        return True
    return on_segment(a, b, c) or on_segment(a, b, d) or on_segment(c, d, a) or on_segment(c, d, b)


def proper_crossing(a, b, c, d):
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    return o1 * o2 < 0 and o3 * o4 < 0


def line_intersection(a, b, c, d):
    """Intersection point of lines ab and cd (assumed non-parallel), exact."""
    # parametrise a + t (b - a)
    den = (b[1] - a[1]) * (d[0] - c[0]) - (b[0] - a[0]) * (d[1] - c[1])
    t = ((c[1] - a[1]) * (d[0] - c[0]) - (c[0] - a[0]) * (d[1] - c[1])) / den
    return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])), t


def edges(poly):
    n = len(poly)
    return [(poly[i], poly[(i + 1) % n]) for i in range(n)]


def self_intersections(poly):
    """All pairs of non-adjacent edges that meet (closed segments)."""
    E = edges(poly)
    n = len(E)
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            if segments_intersect(*E[i], *E[j]):
                out.append((i, j))
    return out


def shoelace2(poly):
    """Twice the signed area (lon-lat plane)."""
    s = F(0)
    for a, b in edges(poly):
        s += a[1] * b[0] - b[1] * a[0]
    return s


def winding_number(poly, p):
    """Winding number of closed polygon around p (p not on boundary)."""
    w = 0
    for a, b in edges(poly):
        if a[0] <= p[0]:
            if b[0] > p[0] and orient(a, b, p) > 0:
                w += 1
        else:
            if b[0] <= p[0] and orient(a, b, p) < 0:
                w -= 1
    return w


def on_boundary(poly, p):
    return any(on_segment(a, b, p) for a, b in edges(poly))


def inside_evenodd(poly, p):
    return winding_number_parity(poly, p)


def winding_number_parity(poly, p):
    c = 0
    for a, b in edges(poly):
        if (a[0] > p[0]) != (b[0] > p[0]):
            # x-coordinate (lon) of crossing at lat p[0]
            x = a[1] + (p[0] - a[0]) * (b[1] - a[1]) / (b[0] - a[0])
            if p[1] < x:
                c += 1
    return c % 2 == 1


def inside_closed(poly, p):
    """Closed region ('on or within'), nonzero rule."""
    return on_boundary(poly, p) or winding_number(poly, p) != 0
