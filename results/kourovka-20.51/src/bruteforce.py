"""Brute-force conjugacy-class counting for split metabelian groups A x| H,
A = Z_{m_1} x ... x Z_{m_r} (each factor acted on by scalar multiplication),
H = Z_{n_1} x ... x Z_{n_s} abelian, generator i acts on factor j by u[i][j].
Elements: (a_vector, h_vector). Classes found by orbit closure under conjugation
by all group generators (independent of any formula)."""
import itertools, sys
from math import gcd

def make_group(ms, ns, u):
    r, s = len(ms), len(ns)
    # check action well-defined: u[i][j]^{n_i} == 1 mod m_j
    for i in range(s):
        for j in range(r):
            assert pow(u[i][j], ns[i], ms[j]) == 1 % ms[j], (i, j)
    def act(h, a):  # h acts on a
        out = []
        for j in range(r):
            c = 1
            for i in range(s):
                c = c * pow(u[i][j], h[i], ms[j]) % ms[j]
            out.append(c * a[j] % ms[j])
        return tuple(out)
    def mul(x, y):
        a, h = x; b, k = y
        hb = act(h, b)
        return (tuple((a[j] + hb[j]) % ms[j] for j in range(r)),
                tuple((h[i] + k[i]) % ns[i] for i in range(s)))
    def inv(x):
        a, h = x
        hi = tuple((-h[i]) % ns[i] for i in range(s))
        b = act(hi, a)
        return (tuple((-b[j]) % ms[j] for j in range(r)), hi)
    elems = [(a, h) for a in itertools.product(*[range(m) for m in ms])
             for h in itertools.product(*[range(n) for n in ns])]
    gens = []
    for j in range(r):
        e = [0] * r; e[j] = 1
        gens.append((tuple(e), tuple([0] * s)))
    for i in range(s):
        e = [0] * s; e[i] = 1
        gens.append((tuple([0] * r), tuple(e)))
    return elems, mul, inv, gens

def num_classes(elems, mul, inv, gens):
    seen = set(); k = 0
    ginv = [inv(g) for g in gens]
    for x in elems:
        if x in seen: continue
        k += 1
        stack = [x]; seen.add(x)
        while stack:
            y = stack.pop()
            for g, gi in zip(gens, ginv):
                z = mul(mul(g, y), gi)
                if z not in seen:
                    seen.add(z); stack.append(z)
    return k

def is_nonabelian(elems, mul, gens):
    return any(mul(g, h) != mul(h, g) for g in gens for h in gens)

def elem_of_order(n, m):
    """unit of multiplicative order exactly n mod m (m prime power or prime)."""
    for x in range(2, m):
        if gcd(x, m) == 1 and pow(x, n, m) == 1 and all(pow(x, n // q, m) != 1 for q in prime_factors(n)):
            return x
    return None

def prime_factors(n):
    f, d = set(), 2
    while d * d <= n:
        while n % d == 0: f.add(d); n //= d
        d += 1
    if n > 1: f.add(n)
    return f

def isprime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** .5) + 1))

if __name__ == "__main__":
    fails = 0; checks = 0
    # 1. Frobenius C_p x| C_n, n | p-1:  k = n + (p-1)/n
    for p in [7, 11, 13, 19, 29, 31, 37, 41, 43, 61, 71, 73, 79, 97, 101, 103, 109, 127, 151, 181]:
        for n in range(2, p):
            if (p - 1) % n: continue
            r = elem_of_order(n, p)
            G = make_group([p], [n], [[r]])
            k = num_classes(*G[:3], G[3]); checks += 1
            if k != n + (p - 1) // n: fails += 1; print("FAIL frob", p, n, k)
    # 2. cyclic kernel Z_m (m composite, odd) with fpf unit of order n: k = n + (m-1)/n
    for m in [49, 91, 133, 169, 247, 343, 361, 403]:
        for n in [3, 5, 7, 9]:
            # need u with u^n=1 and u^d-1 a unit for all proper d|n
            for x in range(2, m):
                if gcd(x, m) == 1 and pow(x, n, m) == 1 and all(gcd(pow(x, d, m) - 1, m) == 1 for d in range(1, n) if n % d == 0):
                    G = make_group([m], [n], [[x]])
                    k = num_classes(*G[:3], G[3]); checks += 1
                    if k != n + (m - 1) // n: fails += 1; print("FAIL fpf", m, n, k)
                    break
    # 3. general A x| C_q, q prime: k = (|A| + (q^2-1)|C_A(s)|)/q
    import random
    random.seed(1)
    for trial in range(40):
        q = random.choice([3, 5])
        ms = random.sample([7, 9, 11, 13, 25, 27, 31, 5, 19], random.randint(1, 3))
        if eval('*'.join(map(str, ms))) * q > 6000: continue
        us = []
        for m in ms:
            cands = [x for x in range(1, m) if gcd(x, m) == 1 and pow(x, q, m) == 1]
            us.append(random.choice(cands))
        G = make_group(ms, [q], [us])
        k = num_classes(*G[:3], G[3]); checks += 1
        A = 1; C = 1
        for m, x in zip(ms, us):
            A *= m; C *= gcd(x - 1, m) if x != 1 else m
        if q * k != A + (q * q - 1) * C: fails += 1; print("FAIL AxCq", ms, us, q, k)
    # 4. H = C3 x C3, three modules with distinct kernels (Lemma: k = 9+3e1+e2+3e3)
    for (p1, p2, p3) in [(7, 7, 7), (7, 13, 1), (7, 13, 19), (13, 7, 31), (7, 19, 13), (1, 1, 7), (31, 7, 7)]:
        ms = [x for x in (p1, p2, p3) if x > 1]
        w = [elem_of_order(3, x) if x > 1 else 1 for x in (p1, p2, p3)]
        # g1 acts (w1,1,w3), g2 acts (1,w2,w3)  -> kernels <g2>, <g1>, <g1 g2^-1>
        u1 = [w[0], 1, w[2]]; u2 = [1, w[1], w[2]]
        keep = [j for j, x in enumerate((p1, p2, p3)) if x > 1]
        G = make_group(ms, [3, 3], [[u1[j] for j in keep], [u2[j] for j in keep]])
        k = num_classes(*G[:3], G[3]); checks += 1
        a = [(x - 1) // 3 for x in (p1, p2, p3)]
        e1 = sum(a); e2 = a[0]*a[1] + a[0]*a[2] + a[1]*a[2]; e3 = a[0]*a[1]*a[2]
        if k != 9 + 3*e1 + e2 + 3*e3: fails += 1; print("FAIL C3xC3", (p1, p2, p3), k)
    # 5. H = C9 cyclic: A1 (order m1, kernel C3) and A2 (fpf faithful, order m2): k = (m1(m2+8)+72)/9
    for (m1, m2) in [(7, 19), (13, 19), (1, 19), (7, 37), (19, 37), (7, 73)]:
        ms = []; us = []
        if m1 > 1: ms.append(m1); us.append(elem_of_order(3, m1))
        ms.append(m2); us.append(elem_of_order(9, m2))
        G = make_group(ms, [9], [us])
        k = num_classes(*G[:3], G[3]); checks += 1
        if 9 * k != m1 * (m2 + 8) + 72: fails += 1; print("FAIL C9", m1, m2, k)
    print(f"checks={checks} fails={fails}")
