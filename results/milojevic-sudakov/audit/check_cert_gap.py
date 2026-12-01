# Auditor wrapper: re-runs scripts/check_cert.py logic with a strengthened poly test.
# Gap found in check_cert.poly_ok: if g(lo) = g(hi) = 0, lo < hi and g has no interior root,
# it returns True although g could be negative on all of (lo,hi).  Here we additionally
# require g(mid) >= 0 whenever there is no interior root, and count how often the gap case occurs.
import sys, runpy
from fractions import Fraction as F
_argv = sys.argv; sys.argv = [_argv[0]]
mod = runpy.run_path(_argv[1], run_name='not_main')
sys.argv = _argv   # path to scripts/check_cert.py (argv ignored)
sp, P = mod['sp'], mod['P']
orig = mod['poly_ok']
gapcases = []
def poly_ok(cnt, m, lo, hi):
    ok = orig(cnt, m, lo, hi)
    g = sp.expand(sum(c * P**k * (1 - P)**(m - k) for k, c in enumerate(cnt)) - P)
    if g != 0 and lo < hi:
        L, H = sp.Rational(lo.numerator, lo.denominator), sp.Rational(hi.numerator, hi.denominator)
        if g.subs(P, L) == 0 and g.subs(P, H) == 0:
            gapcases.append((m, lo, hi))
        if ok:
            assert g.subs(P, (L + H) / 2) >= 0, ('midpoint negative', cnt, lo, hi)
    return ok
mod['main'].__globals__['poly_ok'] = poly_ok
for fn in sys.argv[2:]:
    mod['main'](fn)
print('both-endpoint-zero cases:', len(gapcases), gapcases[:5])
