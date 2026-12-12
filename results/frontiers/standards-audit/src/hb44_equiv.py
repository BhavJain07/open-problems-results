"""Exact recomputation of selected HB 44 (2026) Appendix C Section 5 'Tables of Equivalents' entries.
Each entry: (label, printed, exact Fraction, decimals printed, claimed_exact)."""
from fractions import Fraction as F
import json, sys
inch = F(254, 10000); ft = 12 * inch; yd = 3 * ft; mi = 5280 * ft
lb = F(45359237, 10**8); gr = lb / 7000
gal = 231 * inch**3; bu = F(215042, 100) * inch**3; L = F(1, 1000)
igal = F(454609, 10**8)  # m3
ifloz = igal / 160; floz = gal / 128
E = [
 ('1 water ton (English) = 270.91 U.S. gallons [224 British Imperial gallons exactly]', '270.91', 224 * igal / gal, False),
 ('1 millimeter = 0.039 370 1 inch (exactly)', '0.0393701', F(1, 1000) / inch, True),
 ('1 square kilometer = 247.104 acres', '247.104', F(10**6) / (43560 * ft**2), False),
 ('1 bushel (U.S.) = 35.238 liters', '35.238', bu / L, False),
 ('1 British fluid ounce = 28.412 milliliters', '28.412', ifloz / (L / 1000), False),
 ('1 hectoliter = 26.418 gallons', '26.418', 100 * L / gal, False),
 ('1 British quart = 69.354 cubic inches', '69.354', (igal / 4) / inch**3, False),
 ('1 cubic foot = 28.316 cubic decimeters (liters)', '28.316', ft**3 / L, False),
 ('1 U.S. fluid ounce = 29.573 milliliters', '29.573', floz / (L / 1000), False),
 ('1 barrel, cranberry = 86 45/64 dry quarts [5 826 cubic inches]', str(86 + F(45, 64)), 5826 * inch**3 / (bu / 32), False),
 ('1 barrel, fruits = 105 dry quarts [7 056 cubic inches]', '105', 7056 * inch**3 / (bu / 32), False),
]
out = []
for lab, p, ex, claimed in E:
    pv = F(p) if '/' not in p else F(p)
    dec = len(p.split('.')[1]) if '.' in p else 0
    ulp = F(1, 10**dec)
    err = (pv - ex) / ulp
    out.append(dict(entry=lab, printed=p, exact=str(ex), value=float(ex), err_ulp=float(err), claimed_exact=claimed,
                    status=('CLAIMED-EXACT-BUT-NOT' if claimed and pv != ex else ('WRONG' if abs(err) > 1 else ('ROUNDING' if abs(err) > F(1, 2) else 'ok')))))
    print(f"{out[-1]['status']:22s} {lab:75s} exact={float(ex):.9g} err_ulp={float(err):+.3f}")
json.dump(out, open(sys.argv[1], 'w'), indent=1)
