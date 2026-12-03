"""Independent z3 encoding of the fair+fair theorem (own formulation via t = 1-gamma),
plus a numeric stress test of the concavity proof for large M."""
import time, random, math
import z3


def check(M, sign):
    p1, p2, t = z3.Reals('p1 p2 t')
    s = z3.Solver()
    s.set('timeout', 120000)
    s.add(0 < p1, p1 < 1, 0 < p2, p2 < 1, 0 < t, t < 1)
    s.add(p1 * p2 ** (M - 1) == (1 - p1) * (1 - p2) ** (M - 1))
    q0 = z3.RealVal(1) / 2 + t * (p1 - z3.RealVal(1) / 2)
    q = z3.RealVal(1) / 2 + t * (p2 - z3.RealVal(1) / 2)
    G = q0 * q ** (M - 1) - (1 - q0) * (1 - q) ** (M - 1)
    if sign == 'win':
        s.add(p1 < z3.RealVal(1) / 2, G <= 0)
    else:
        s.add(p1 > z3.RealVal(1) / 2, G >= 0)
    t0 = time.time(); r = s.check(); return r, time.time() - t0


for M in range(3, 11):
    for sg in ('win', 'lose'):
        r, dt = check(M, sg)
        print(f"M={M} {sg}: negation {r} ({dt:.2f}s)")

# M=2: fair+fair mixture is exactly fair (no paradox)
p1, t = z3.Reals('p1 t'); s = z3.Solver()
p2 = 1 - p1
q0 = 0.5 + t * (p1 - 0.5); q = 0.5 + t * (p2 - 0.5)
s.add(0 < p1, p1 < 1, 0 < t, t < 1, q0 * q - (1 - q0) * (1 - q) != 0)
print("M=2 fair+fair mix not fair:", s.check())

# numeric stress test of the hand proof inequality (M-1) g(z) > g((M-1) z) for large M
worst = 1e9
for _ in range(200000):
    M = random.randint(3, 200); tt = random.random(); z = 10 ** random.uniform(-4, 1)
    g = lambda x: math.atanh(tt * math.tanh(x))
    worst = min(worst, (M - 1) * g(z) - g((M - 1) * z))
print("min of (M-1)g(z)-g((M-1)z) over 2e5 random samples (should be >0):", worst)
