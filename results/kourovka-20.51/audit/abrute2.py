"""Extra brute-force checks of Cor 2.2 (q*k = |A| + (q^2-1)|C_A(sigma)|) with fixed points / non-coprime
parts, and of the C_3xC_3 and C_9 families (auditor). Reuses abrute.semidirect_k via exec of its defs."""
import sys, random, math
src = open(__file__.replace('abrute2.py', 'abrute.py')).read().split('fails = 0; tests = 0')[0]
exec(src)
random.seed(2051)
def diag(mods, mults, n):
    d = len(mods)
    B = [[mods[i] if i == j else 0 for j in range(d)] for i in range(d)]
    M = [[mults[i] if i == j else 0 for j in range(d)] for i in range(d)]
    return semidirect_k(B, M, n)
def fixed(mods, mults):
    return math.prod(sum(1 for a in range(m) if (c*a - a) % m == 0) for m, c in zip(mods, mults))
fails = 0; cnt = 0
cases = [([7, 19, 5], [2, 7, 1]), ([9], [4]), ([9, 7], [7, 2]), ([27], [10]), ([13, 13], [3, 1]), ([25, 7], [1, 4])]
# random diagonal cases, q = 3 and q = 5
for _ in range(25):
    q = random.choice([3, 5])
    mods, mults = [], []
    for _ in range(random.randint(1, 3)):
        m = random.choice([5, 7, 9, 11, 13, 25, 27, 31, 41])
        opts = [c for c in range(1, m) if math.gcd(c, m) == 1 and pow(c, q, m) == 1]
        mods.append(m); mults.append(random.choice(opts))
    if math.prod(mods) * q <= 6000: cases.append((mods, mults))
for mods, mults in cases:
    q = 3 if all(pow(c, 3, m) == 1 for m, c in zip(mods, mults)) else 5
    k, order, nonab = diag(mods, mults, q)
    pred = (math.prod(mods) + (q*q - 1) * fixed(mods, mults))
    cnt += 1
    if q * k != pred:
        fails += 1; print("FAIL", mods, mults, q, k, pred / q)
print("Cor 2.2 tests", cnt, "fails", fails)
# C_9 family: A1 = Z/m1 acted on by c1 of order 3 (kernel C_3 of C_9), A2 = Z/m2 by c2 of order 9 fpf
for (m1, c1, m2, c2) in [(7, 2, 19, 4), (13, 3, 19, 4), (7, 2, 37, 7)]:
    assert pow(c2, 9, m2) == 1 and pow(c2, 3, m2) != 1
    k, order, nonab = diag([m1, m2], [c1, c2], 9)
    print("C9 family", (m1, m2), "k", k, "formula", (m1 * (m2 + 8) + 72) / 9)
