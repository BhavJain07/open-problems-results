"""Reference (non-verified) model of the cliff atlas, exact Fractions.
Mirrors Formal/CliffAtlas/*.lean; used for exploration and cross-checking the
Lean evaluation and PolicyEngine. All parameters cited in SOURCES.md."""
from fractions import Fraction as F
import math

# ---------- poverty guidelines ----------
def fpl25(n): return 15650 + 5500 * (n - 1)   # 90 FR 5917 (2025), used by 36B for TY2026
def fpl26(n): return 15960 + 5680 * (n - 1)   # 91 FR 1797 (2026), used by Medicaid/CHIP

# ---------- federal income tax 2026 (Rev. Proc. 2025-32) ----------
BRACKETS = {
    'single': [(0, F(10, 100)), (12400, F(12, 100)), (50400, F(22, 100)), (105700, F(24, 100)), (201775, F(32, 100))],
    'hoh':    [(0, F(10, 100)), (17700, F(12, 100)), (67450, F(22, 100)), (105700, F(24, 100)), (201750, F(32, 100))],
    'mfj':    [(0, F(10, 100)), (24800, F(12, 100)), (100800, F(22, 100)), (211400, F(24, 100)), (403550, F(32, 100))],
}
STD = {'single': 16100, 'hoh': 24150, 'mfj': 32200}

def bracket_tax(status, ti):
    br = BRACKETS[status]; t = F(0)
    for i, (lo, r) in enumerate(br):
        hi = br[i + 1][0] if i + 1 < len(br) else None
        if ti > lo:
            t += r * ((min(ti, hi) if hi is not None else ti) - lo)
    return t

# EITC: (credit rate, earned income amount, max credit, phaseout rate, thr other, thr mfj)
EITC = {0: (F(765, 10000), 8680, 664, F(765, 10000), 10860, 18140),
        1: (F(34, 100), 13020, 4427, F(1598, 10000), 23890, 31160),
        2: (F(40, 100), 18290, 7316, F(2106, 10000), 23890, 31160),
        3: (F(45, 100), 18290, 8231, F(2106, 10000), 23890, 31160)}

def eitc(status, k, e):
    cr, ea, mx, pr, thr, thrj = EITC[min(k, 3)]
    th = thrj if status == 'mfj' else thr
    return max(F(0), min(cr * e, F(mx)) - pr * max(F(0), e - th))

def fed_tax(status, k, e):
    """returns income tax after nonrefundable CTC, minus ACTC and EITC (can be <0)"""
    ti = max(F(0), e - STD[status])
    t = bracket_tax(status, ti)
    ctc = F(2200 * k)
    nonref = min(ctc, t)
    actc = min(ctc - nonref, F(1700 * k), F(15, 100) * max(F(0), e - 2500))
    return t - nonref - actc - eitc(status, k, e)

def fica(e): return F(765, 10000) * e

# ---------- Pennsylvania PIT ----------
def pa_tax(married, k, e, fed_eitc):
    base = (13000 if married else 6500) + 9500 * k
    if e <= base: pct = 100
    else: pct = max(0, 100 - 10 * math.ceil((e - base) / 250))
    gross = F(307, 10000) * e
    return gross * (100 - pct) / 100 - fed_eitc / 10   # Working Pennsylvanians Tax Credit 10%

# ---------- SNAP FY2026 ----------
MAXA = {1: 298, 2: 546, 3: 785, 4: 994}
SDED = {1: 209, 2: 209, 3: 209, 4: 223}
GROSS = {'TX': {1: 2152, 2: 2909, 3: 3665, 4: 4421},   # 165% table
         'PA': {1: 2610, 2: 3526, 3: 4442, 4: 5360}}   # 200%
SUA = {'TX': 445, 'PA': 857}
RENT = 1000
SHELTER_CAP = 744

def snap_month(state, n, e, rent=RENT):
    g = F(e) / 12
    if g > GROSS[state][n]: return F(0)
    adj = max(F(0), g - g / 5 - SDED[n])
    shelter = F(rent + SUA[state])
    exs = min(F(SHELTER_CAP), max(F(0), shelter - adj / 2))
    net = max(F(0), adj - exs)
    ben = MAXA[n] - F(3, 10) * net
    if n <= 2: return max(ben, F(24))
    return max(ben, F(0))

# ---------- ACA 36B 2026 ----------
APCT = [(F(0), F(133, 100), F(210, 10000), F(210, 10000)),
        (F(133, 100), F(150, 100), F(314, 10000), F(419, 10000)),
        (F(150, 100), F(200, 100), F(419, 10000), F(660, 10000)),
        (F(200, 100), F(250, 100), F(660, 10000), F(844, 10000)),
        (F(250, 100), F(300, 100), F(844, 10000), F(996, 10000)),
        (F(300, 100), F(401, 100), F(996, 10000), F(996, 10000))]

def app_pct(x):
    for lo, hi, a, b in APCT:
        if lo <= x < hi:
            if hi == F(401, 100): return a
            return a + (b - a) * (x - lo) / (hi - lo)
    raise ValueError

def ptc(n, e, bench):
    x = F(e) / fpl25(n)
    if x < 1 or x > 4 or bench == 0: return F(0)
    return max(F(0), bench - app_pct(x) * e)

AGE = {0: F(765, 1000), 4: F(765, 1000), 8: F(765, 1000), 30: F(1135, 1000), 35: F(1222, 1000),
       40: F(1278, 1000), 60: F(2714, 1000)}
BENCH40 = {'TX': 661, 'PA': 572, 'US': 625}

def prem(state, age): return 12 * F(BENCH40[state]) * AGE[age] / AGE[40]

# ---------- Medicaid / CHIP ----------
def kid_medicaid_limit(state, age):
    if state == 'TX': return 144 if age < 6 else 133
    return 157 if age < 6 else 133

CHIP_LIMIT = {'TX': 201, 'PA': 314}

def health_cost(state, adults, kids, e, married):
    """cost of covering every member with benchmark-equivalent coverage"""
    n = len(adults) + len(kids)
    mon = F(e) / 12
    fm = F(fpl26(n)) / 12
    pct = mon / fm * 100          # % of 2026 FPL
    # adults
    if state == 'PA':
        adult_mcaid = pct <= 138
    else:
        if kids:
            lim = {2: 196, 3: 230, 4: 285 if married else 277}[n]   # TX TP08, fixed dollars
            adult_mcaid = mon <= lim + fm * F(5, 100)
        else:
            adult_mcaid = False
    cf = [] if adult_mcaid else list(adults)
    chip_cost = F(0)
    chip_kids = []
    mk_kids = []
    for a in kids:
        if pct <= kid_medicaid_limit(state, a) + 5: continue
        if pct <= CHIP_LIMIT[state] + 5: chip_kids.append(a)
        else: mk_kids.append(a)
    if chip_kids:
        if state == 'TX':
            fee = 0 if pct <= 151 else (35 if pct <= 186 else 50)
            chip_cost += fee
        else:
            m = 0 if pct <= 208 else (65 if pct <= 262 else (91 if pct <= 288 else 104))
            chip_cost += 12 * m * len(chip_kids)
    def mkt(members):
        b = sum(prem(state, a) for a in members)
        return b - ptc(n, e, b)
    opt1 = mkt(cf + mk_kids)
    if state == 'PA' and mk_kids:
        opt2 = mkt(cf) + 12 * 281 * len(mk_kids)
        return chip_cost + min(opt1, opt2)
    return chip_cost + opt1

HH = {
    'single40': (['single'], [40], [], False),
    'single60': (['single'], [60], [], False),
    'parent1':  (['hoh'], [30], [4], False),
    'parent2':  (['hoh'], [30], [4, 8], False),
    'couple2':  (['mfj'], [35, 35], [4, 8], True),
}

def net(state, hh, e):
    (status,), adults, kids, married = HH[hh]
    k = len(kids); n = len(adults) + k
    e = F(e)
    r = e - fica(e) - fed_tax(status, k, e)
    if state == 'PA':
        r -= pa_tax(married, k, e, eitc(status, k, e))
    r += 12 * snap_month(state, n, e)
    r -= health_cost(state, adults, kids, e, married)
    return r

def atlas(state, hh, top=150000):
    vals = [net(state, hh, e) for e in range(top + 1)]
    drops = [e for e in range(top) if vals[e + 1] < vals[e]]
    runs = []
    for e in drops:
        if runs and runs[-1][1] == e - 1: runs[-1][1] = e
        else: runs.append([e, e])
    out = []
    for a, b in runs:
        loss = vals[a] - vals[b + 1]
        # recovery: first E' > b+1 with net >= net(a)
        rec = next((x for x in range(b + 1, top + 1) if vals[x] >= vals[a]), None)
        out.append((a, b, float(loss), rec))
    return out

if __name__ == '__main__':
    import sys
    for st in ['TX', 'PA']:
        for hh in ['single40', 'single60', 'parent1', 'parent2', 'couple2']:
            res = atlas(st, hh)
            print(st, hh, len(res))
            for a, b, loss, rec in res:
                print(f"   [{a},{b}] loss {loss:.2f} recover at {rec}")
