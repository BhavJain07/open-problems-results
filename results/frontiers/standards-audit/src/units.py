"""Exact unit model with dimension vectors.

A quantity is Q(c, k, dim): value c * pi**k (c a Fraction) in coherent SI units,
with dim a tuple of integer exponents over (m, kg, s, A, K, mol, cd, rad).
Plane angle is carried as a pseudo-dimension 'rad' so that angle slips are caught;
it is dropped (treated as dimensionless) only when explicitly requested.
"""
from fractions import Fraction as F
import mpmath

mpmath.mp.dps = 60
BASES = ('m', 'kg', 's', 'A', 'K', 'mol', 'cd', 'rad')


class Q:
    __slots__ = ('c', 'k', 'dim')

    def __init__(self, c, k=0, dim=(0,) * 8):
        self.c = F(c)
        self.k = k
        self.dim = tuple(dim)

    def __mul__(self, o):
        if not isinstance(o, Q):
            o = Q(o)
        return Q(self.c * o.c, self.k + o.k, tuple(a + b for a, b in zip(self.dim, o.dim)))

    __rmul__ = __mul__

    def __truediv__(self, o):
        if not isinstance(o, Q):
            o = Q(o)
        return Q(self.c / o.c, self.k - o.k, tuple(a - b for a, b in zip(self.dim, o.dim)))

    def __rtruediv__(self, o):
        return Q(o) / self

    def __pow__(self, n):
        return Q(self.c ** n, self.k * n, tuple(a * n for a in self.dim))

    def mp(self):
        return mpmath.mpf(self.c.numerator) / self.c.denominator * mpmath.pi ** self.k

    def dimstr(self):
        return '·'.join(f'{b}^{e}' if e != 1 else b for b, e in zip(BASES, self.dim) if e) or '1'

    def __repr__(self):
        return f'Q({float(self.mp()):.10g} {self.dimstr()}{" exact" if self.k == 0 else " (pi)"})'


def base(i):
    d = [0] * 8
    d[i] = 1
    return Q(1, 0, d)


m, kg, s, A, K, mol, cd, rad = (base(i) for i in range(8))
one = Q(1)
PI = Q(1, 1)

# ---- SI derived and accepted units -------------------------------------------------
N = kg * m / s ** 2
Pa = N / m ** 2
J = N * m
W = J / s
C = A * s
V = W / A
Fd = C / V
Ohm = V / A
Sie = 1 / Ohm
Wb = V * s
T = Wb / m ** 2
H = Wb / A
sr = rad ** 2
lm = cd * sr
lx = lm / m ** 2
Hz = 1 / s
Bq = 1 / s
Gy = J / kg
Sv = J / kg
L = F(1, 1000) * m ** 3
g = F(1, 1000) * kg
minute = 60 * s
hour = 3600 * s
day = 86400 * s
deg = PI * rad / 180
degC_int = K  # temperature interval

# ---- Exact defining constants (as used in SP 811, 2008) -----------------------------
g_n = F('9.80665') * m / s ** 2
ft = F('0.3048') * m
inch = F('0.0254') * m
yd = 3 * ft
mi = 5280 * ft
ft_us = F(1200, 3937) * m
mi_us = 5280 * ft_us
lb = F('0.45359237') * kg
oz = lb / 16
gr = lb / 7000
oz_troy = 480 * gr
lb_troy = 12 * oz_troy
dwt = 24 * gr
lbf = lb * g_n
kgf = kg * g_n
gal = 231 * inch ** 3
gal_imp = F('4.54609') * L
bu = F('2150.42') * inch ** 3
degF_int = F(5, 9) * K
cal_th = F('4.184') * J
cal_IT = F('4.1868') * J
Btu_IT = cal_IT / (g * K) * lb * degF_int   # 1055.055 852 62 J exactly
Btu_th = cal_th / (g * K) * lb * degF_int   # 1054.350 264 488 ... J
c_light = 299792458 * m / s
atm = 101325 * Pa
mmHg = F('13.5951') * F(1000) * kg / m ** 3 * g_n * F(1, 1000) * m  # conventional
mmH2O = F(1000) * kg / m ** 3 * g_n * F(1, 1000) * m             # conventional
hp = 550 * ft * lbf / s
slug = lbf * s ** 2 / ft
poundal = lb * ft / s ** 2
# CODATA 2006 values in force for SP 811 (2008): measured, not exact
e_2006 = F('1.602176487e-19') * C
Faraday_2006 = F('96485.3399') * C / mol
