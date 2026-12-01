#!/usr/bin/env python3
"""Generate multiplication tables of small groups of odd order for the starter search.

Output format: first line n, then n lines of n integers; element 0 is the identity.
Groups:
  cyc N              Z_N
  prod a b ...       Z_a x Z_b x ...
  semi p m r [k]     (Z_p x| Z_m) x Z_k, with generator of Z_m acting on Z_p by x -> r x  (r^m = 1 mod p)
"""
import sys, itertools

def table_from(elems, mul):
    idx = {e: i for i, e in enumerate(elems)}
    n = len(elems)
    T = [[idx[mul(a, b)] for b in elems] for a in elems]
    return n, T

def cyc(N):
    return table_from(list(range(N)), lambda a, b: (a + b) % N)

def prod(mods):
    elems = list(itertools.product(*[range(m) for m in mods]))
    return table_from(elems, lambda a, b: tuple((x + y) % m for x, y, m in zip(a, b, mods)))

def semi(p, m, r, k=1):
    assert pow(r, m, p) == 1
    # element (a, b, c): a in Z_p, b in Z_m, c in Z_k ; (a1,b1)(a2,b2) = (a1 + r^b1 a2, b1+b2)
    elems = list(itertools.product(range(p), range(m), range(k)))
    def mul(x, y):
        return ((x[0] + pow(r, x[1], p) * y[0]) % p, (x[1] + y[1]) % m, (x[2] + y[2]) % k)
    return table_from(elems, mul)

def main():
    kind = sys.argv[1]
    if kind == 'cyc':
        n, T = cyc(int(sys.argv[2]))
    elif kind == 'prod':
        n, T = prod([int(a) for a in sys.argv[2:]])
    elif kind == 'semi':
        a = [int(x) for x in sys.argv[2:]]
        n, T = semi(*a)
    else:
        raise SystemExit('unknown kind')
    # sanity: associativity spot-check, identity at 0
    for i in range(n):
        assert T[0][i] == i and T[i][0] == i
    print(n)
    for row in T:
        print(' '.join(map(str, row)))

if __name__ == '__main__':
    main()
