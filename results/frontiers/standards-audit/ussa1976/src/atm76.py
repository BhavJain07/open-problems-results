"""U.S. Standard Atmosphere 1976 (NASA-TM-X-74335), 0-86 km model.

All constants and equations are taken from Part 1 of the document
(printed pages 2-20), as read from the page images:
  Table 2/3/4 constants, eq (17) gravity, eq (18)/(19) H<->Z,
  eq (23) T_M(H), eq (33a)/(33b) pressure, eq (41) N, eq (42) rho,
  eq (44) H_P, eq (46) V, eq (47) L, eq (48)/(49) nu, eq (50) C_s,
  eq (51) mu, eq (52) eta, eq (53) k_t.
Computed in mpmath at 40 significant digits.
"""
import sys
sys.path.insert(0, '~/Library/Python/3.9/lib/python/site-packages')
import mpmath as mp

mp.mp.dps = 40
F = mp.mpf

# ---- Category I / II constants (text values; Table 2 typos corrected) ----
k_B = F('1.380622e-23')      # N m / K
NA = F('6.022169e26')        # 1/kmol
RSTAR = F('8.31432e3')       # N m/(kmol K)   (text p.3; Table 2 prints e-3)
G0 = F('9.80665')            # m/s^2
R0 = F('6356766')            # m  (text p.4/p.8; Table 2 prints 6.356766e6 km)
M0 = F('28.9644')            # kg/kmol
P0 = F('101325')             # Pa
T0 = F('288.15')             # K
BETA = F('1.458e-6')         # kg/(s m K^1/2)
S_SUTH = F('110.4')          # K (eq 51 text; Table 2 and p.4 print 110)
GAMMA = F('1.40')
SIGMA = F('3.65e-10')        # m (Table 2 prints 3.65e-1)
TORR_TABLE1 = F('133.322')   # Pa per torr as printed in Table 1
TORR = P0 / 760              # exact torr; reproduces the sea-level entry 7.60000+2

# Table 4: geopotential layer bases (km') and gradients (K/km')
HB = [F(0), F(11), F(20), F(32), F(47), F(51), F(71), F('84.8520')]
LB = [F('-6.5'), F(0), F('1.0'), F('2.8'), F(0), F('-2.8'), F('-2.0')]
HB = [h * 1000 for h in HB]           # m'
LB = [l / 1000 for l in LB]           # K/m'

GMR = G0 * M0 / RSTAR                 # g0' M0 / R*  (K/m')

# base temperatures and pressures
TB = [T0]
for i in range(6):
    TB.append(TB[i] + LB[i] * (HB[i + 1] - HB[i]))
PB = [P0]
for i in range(6):
    if LB[i] != 0:
        PB.append(PB[i] * (TB[i] / (TB[i] + LB[i] * (HB[i + 1] - HB[i]))) ** (GMR / LB[i]))
    else:
        PB.append(PB[i] * mp.exp(-GMR * (HB[i + 1] - HB[i]) / TB[i]))


def layer(H):
    H = F(H)
    b = 0
    for i in range(1, 7):
        if H >= HB[i]:
            b = i
    return b


def TM_of_H(H):
    H = F(H)
    b = layer(H)
    return TB[b] + LB[b] * (H - HB[b])


def P_of_H(H):
    H = F(H)
    b = layer(H)
    if LB[b] != 0:
        return PB[b] * (TB[b] / (TB[b] + LB[b] * (H - HB[b]))) ** (GMR / LB[b])
    return PB[b] * mp.exp(-GMR * (H - HB[b]) / TB[b])


def H_of_Z(Z, r0=None):
    r0 = R0 if r0 is None else F(r0)
    Z = F(Z)
    return r0 * Z / (r0 + Z)


def Z_of_H(H, r0=None):
    r0 = R0 if r0 is None else F(r0)
    H = F(H)
    return r0 * H / (r0 - H)


def g_of_Z(Z, r0=None):
    r0 = R0 if r0 is None else F(r0)
    return G0 * (r0 / (r0 + F(Z))) ** 2


def kt_of_T(T, c=F('2.64638e-3')):
    T = F(T)
    return c * T ** F(1.5) / (T + F('245.4') * mp.power(10, -12 / T))


def mu_of_T(T, S=None):
    S = S_SUTH if S is None else F(S)
    T = F(T)
    return BETA * T ** F(1.5) / (T + S)


# coefficient that reproduces the printed Table III k_t mantissas (fitted interval
# [2.650186e-3, 2.650190e-3]); eq (53) prints 2.64638e-3
KT_TABLE_C = F('2.650188e-3')

MU0 = mu_of_T(T0)
KT0 = kt_of_T(T0)
RHO0 = P0 * M0 / (RSTAR * T0)


def props(Z=None, H=None):
    """All tabulated quantities below 86 km, as functions of Z or H.
    Below 86 km the tables use M = M0, T = T_M (document section 1.2.4)."""
    if H is None:
        H = H_of_Z(Z)
    if Z is None:
        Z = Z_of_H(H)
    Z = F(Z); H = F(H)
    TM = TM_of_H(H)
    T = TM
    P = P_of_H(H)
    rho = P * M0 / (RSTAR * TM)
    g = g_of_Z(Z)
    Hp = RSTAR * TM / (g * M0)
    n = NA * P / (RSTAR * T)
    V = mp.sqrt(8 * RSTAR * TM / (mp.pi * M0))
    L = mp.sqrt(2) * RSTAR * T / (2 * mp.pi * NA * SIGMA ** 2 * P)
    nu = V / L
    Cs = mp.sqrt(GAMMA * RSTAR * TM / M0)
    mu = mu_of_T(T)
    eta = mu / rho
    kt = kt_of_T(T)
    return dict(Z=Z, H=H, T=T, t=T - F('273.15'), TM=TM, P_mb=P / 100,
                P_torr=P / TORR, P_ratio=P / P0, rho=rho, rho_ratio=rho / RHO0,
                g=g, Hp=Hp, n=n, V=V, nu=nu, L=L, M=M0,
                Cs=Cs, mu=mu, mu_ratio=mu / MU0, eta=eta,
                eta_ratio=eta / (MU0 / RHO0), kt=kt, kt_ratio=kt / KT0,
                kt_fit=kt_of_T(T, KT_TABLE_C))


if __name__ == '__main__':
    for k, v in props(Z=0).items():
        print(k, mp.nstr(v, 12))
    print('TB', [mp.nstr(t, 10) for t in TB])
    print('PB', [mp.nstr(p, 10) for p in PB])
