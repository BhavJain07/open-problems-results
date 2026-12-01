#!/usr/bin/env python3
"""Generate multiplication tables of odd-order groups (identity = element 0).
Output format: line 1 'n', then n lines of n integers: row x, col y = index of x*y.
Each group is verified to satisfy the group axioms."""
import itertools, sys, os

def write(name, elems, mul):
    idx = {e: i for i, e in enumerate(elems)}
    n = len(elems)
    T = [[idx[mul(a, b)] for b in elems] for a in elems]
    # verify: identity 0, associativity, inverses
    assert all(T[0][i] == i and T[i][0] == i for i in range(n))
    for a in range(n):
        assert sorted(T[a]) == list(range(n))
    for a, b, c in itertools.product(range(n), repeat=3):
        assert T[T[a][b]][c] == T[a][T[b][c]]
    abelian = all(T[a][b] == T[b][a] for a in range(n) for b in range(n))
    with open(os.path.join(sys.argv[1], name + '.tbl'), 'w') as f:
        f.write(f"{n}\n")
        for r in T:
            f.write(' '.join(map(str, r)) + '\n')
    print(name, n, 'abelian' if abelian else 'nonabelian')

def cyclic(n):
    return list(range(n)), lambda a, b: (a + b) % n

def semidirect(p, q, r):
    """Z_p x| Z_q with generator of Z_q acting by multiplication by r (r^q = 1 mod p).
    Elements (a,b), (a1,b1)(a2,b2) = (a1 + r^b1 a2, b1+b2)."""
    assert pow(r, q, p) == 1 and r % p != 1
    el = [(a, b) for b in range(q) for a in range(p)]
    return el, lambda x, y: ((x[0] + pow(r, x[1], p) * y[0]) % p, (x[1] + y[1]) % q)

if __name__ == '__main__':
    out = sys.argv[1]
    for n in range(47, 67, 2):
        e, m = cyclic(n); write(f'Z{n}', e, m)
    # order 63, abelian non-cyclic: Z3 x Z21
    el = [(a, b) for a in range(3) for b in range(21)]
    write('Z3xZ21', el, lambda x, y: ((x[0]+y[0]) % 3, (x[1]+y[1]) % 21))
    # order 55: Z11 x| Z5 (r=3: 3^5=243=1 mod 11)
    e, m = semidirect(11, 5, 3); write('Z11sdZ5', e, m)
    # order 57: Z19 x| Z3 (r=7: 7^3=343=1 mod 19)
    e, m = semidirect(19, 3, 7); write('Z19sdZ3', e, m)
    # order 63: Z7 x| Z9 with Z9 acting through Z3 (r=2: 2^3=8=1 mod 7)
    e, m = semidirect(7, 9, 2); write('Z7sdZ9', e, m)
    # order 63: Z3 x (Z7 x| Z3)
    e1, m1 = semidirect(7, 3, 2)
    el = [(c, x) for c in range(3) for x in e1]
    write('Z3x(Z7sdZ3)', el, lambda x, y: ((x[0]+y[0]) % 3, m1(x[1], y[1])))
    # order 39 and 21 non-abelian are below the lower bound; not needed.
