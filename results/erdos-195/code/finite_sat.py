"""Literal finite version: is there an ordering of [-n, n] with no monotone k-AP (k = 3 or 4)?
Encoding: o(u,v) (u<v) true iff u is listed before v; transitivity; for every k-AP
forbid both monotone orientations.  Writes DIMACS; decode/verify with --decode.
(The answer is YES for every n and k>=3 by Davis-Entringer-Graham-Simmons; this is only a
sanity/certificate run.)"""
import sys, itertools

def build(n, k):
    vals = list(range(-n, n + 1)); N = len(vals)
    idx = {}
    for i in range(N):
        for j in range(i + 1, N):
            idx[(vals[i], vals[j])] = len(idx) + 1
    def before(u, v):  # literal "u before v"
        return idx[(u, v)] if u < v else -idx[(v, u)]
    cls = []
    for a, b, c in itertools.combinations(vals, 3):
        # transitivity in both directions on the triple
        for (x, y, z) in itertools.permutations((a, b, c)):
            cls.append([-before(x, y), -before(y, z), before(x, z)])
    for a in vals:
        for r in range(1, 2 * n + 1):
            ap = [a + i * r for i in range(k)]
            if ap[-1] > n: break
            cls.append([-before(ap[i], ap[i + 1]) for i in range(k - 1)])
            cls.append([-before(ap[i + 1], ap[i]) for i in range(k - 1)])
    return vals, idx, cls

def verify(order, k):
    pos = {x: i for i, x in enumerate(order)}
    S = set(order)
    for a in order:
        for b in order:
            if a == b: continue
            r = b - a
            ap = [a + i * r for i in range(k)]
            if all(x in S for x in ap) and all(pos[ap[i]] < pos[ap[i + 1]] for i in range(k - 1)):
                return False
    return True

if __name__ == '__main__':
    n, k = int(sys.argv[1]), int(sys.argv[2])
    vals, idx, cls = build(n, k)
    if len(sys.argv) > 3 and sys.argv[3] == '--decode':
        model = set()
        for line in open(sys.argv[4]):
            if line.startswith('v'):
                model |= {int(t) for t in line.split()[1:] if int(t) > 0}
        from functools import cmp_to_key
        def cmp(u, v):
            if u == v: return 0
            lit = idx[(u, v)] if u < v else idx[(v, u)]
            ub = (lit in model) if u < v else (lit not in model)
            return -1 if ub else 1
        order = sorted(vals, key=cmp_to_key(cmp))
        print('n=%d k=%d verified=%s' % (n, k, verify(order, k)))
        print(' '.join(map(str, order)))
    else:
        print('p cnf %d %d' % (len(idx), len(cls)))
        for c in cls:
            print(' '.join(map(str, c)) + ' 0')
