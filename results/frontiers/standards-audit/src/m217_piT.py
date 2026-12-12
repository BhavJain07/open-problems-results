"""Recompute an Arrhenius pi_T table; report entries not equal to the formula value rounded to 2 s.f.
Usage: python3 m217_piT.py table.txt [T0 step]"""
import sys, mpmath
mpmath.mp.dps = 40
k = mpmath.mpf('8.617e-5')
T0, step = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (25, 5)
pref = mpmath.mpf(sys.argv[4]) if len(sys.argv) > 4 else mpmath.mpf('0.1')
def sig_ok(printed, val):
    s = printed.upper()
    mant = s.split('E')[0].lstrip('.').lstrip('0').replace('.', '') or '0'
    # number of significant digits printed; at least 1
    p = mpmath.mpf(s)
    # decimal places / ulp
    digits = ''.join(ch for ch in s.split('E')[0] if ch.isdigit()).lstrip('0').rstrip('0')
    sf = max(2, len(digits))   # tables are printed to 2 significant figures
    ulp = mpmath.mpf(10) ** (mpmath.floor(mpmath.log10(abs(p))) - sf + 1)
    return (p - val) / ulp
bad = 0; n = 0
for line in open(sys.argv[1]):
    if line.startswith('#') or not line.strip(): continue
    name, Ea, Tref, vals = line.strip().split('|')
    Ea = mpmath.mpf(Ea); Tref = mpmath.mpf(Tref)
    for i, v in enumerate(vals.split()):
        T = T0 + step * i
        val = pref * mpmath.exp(-Ea / k * (1 / (T + 273) - 1 / Tref))
        u = sig_ok(v, val); n += 1
        flag = '' if abs(u) <= 0.5 else ('ROUND' if abs(u) <= 1 else 'BAD')
        if flag:
            bad += 1
            print(f'{flag:5s} {name:12s} T={T:4d} printed={v:>10s} formula={mpmath.nstr(val, 6):>12s} err_ulp={float(u):+.2f}')
print(f'{n} entries, {bad} flagged')
