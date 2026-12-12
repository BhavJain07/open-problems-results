"""Audit NIST Handbook 44 (2026) Appendix C, Section 4 conversion matrices.
Every cell is recomputed exactly from the unit definitions (Fractions, international foot
unless the column says survey foot). Underlined cells are claimed exact.
Usage: python3 hb44_audit.py hb44_tables.json results.json"""
import sys, re, json
from fractions import Fraction as F
import mpmath
mpmath.mp.dps = 50

inch = F(254, 10000)
ft = 12 * inch
yd = 3 * ft
mi = 5280 * ft
sft = F(1200, 3937)            # U.S. survey foot
lb = F(45359237, 10**8)
gr = lb / 7000
gal = 231 * inch**3
bu = F(215042, 100) * inch**3
L = F(1, 1000)
g_n = F(980665, 10**5)
mmHg = F(135951, 10) * g_n / 1000          # 13 595.1 kg/m3 x g_n x 1 mm
inH2O = F(999972, 1000) * g_n * inch       # 999.972 kg/m3 (4 C) x g_n x 1 in
lbf = lb * g_n

def length(f):  # f = foot in metres
    return {'foot': f, 'link': F(66, 100) * f, 'rod': F(33, 2) * f, 'chain': 66 * f,
            'mile': 5280 * f, 'fathom': 6 * f, 'furlong': 660 * f, 'league': 3 * 5280 * f,
            "cable": 720 * f}

LEN = {'inch': inch, 'inches': inch, 'foot': ft, 'feet': ft, 'yard': yd, 'yards': yd, 'mile': mi, 'miles': mi,
       'centimeter': F(1, 100), 'centimeters': F(1, 100), 'meter': F(1), 'meters': F(1),
       'link': F(66, 100) * ft, 'links': F(66, 100) * ft, 'rod': F(33, 2) * ft, 'rods': F(33, 2) * ft,
       'chain': 66 * ft, 'chains': 66 * ft, 'mil': inch / 1000, 'millimeters': F(1, 1000),
       'micrometers': F(1, 10**6)}
AREA = {'square inch': inch**2, 'square inches': inch**2, 'square foot': ft**2, 'square feet': ft**2,
        'square yard': yd**2, 'square yards': yd**2, 'square mile': mi**2, 'square miles': mi**2,
        'square centimeter': F(1, 10**4), 'square centimeters': F(1, 10**4), 'square meter': F(1),
        'square meters': F(1), 'square rod': (F(33, 2) * ft)**2, 'square rods': (F(33, 2) * ft)**2,
        'square chain': (66 * ft)**2, 'square chains': (66 * ft)**2, 'acre': 43560 * ft**2,
        'acres': 43560 * ft**2, 'hectare': F(10**4), 'hectares': F(10**4)}
VOL = {'cubic inch': inch**3, 'cubic inches': inch**3, 'cubic foot': ft**3, 'cubic feet': ft**3,
       'cubic yard': yd**3, 'cubic yards': yd**3, 'cubic centimeter': F(1, 10**6),
       'milliliters (cubic centimeters)': F(1, 10**6), 'cubic decimeter': L, 'liters (cubic decimeters)': L,
       'cubic meter': F(1), 'cubic meters': F(1), 'dry pint': bu / 64, 'dry pints': bu / 64,
       'dry quart': bu / 32, 'dry quarts': bu / 32, 'peck': bu / 4, 'pecks': bu / 4, 'bushel': bu,
       'bushels': bu, 'liter': L, 'liters': L, 'milliliter': L / 1000, 'milliliters': L / 1000,
       'minim': gal / 61440, 'minims': gal / 61440, 'fluid dram': gal / 1024, 'fluid drams': gal / 1024,
       'fluid ounce': gal / 128, 'fluid ounces': gal / 128, 'gill': gal / 32, 'gills': gal / 32,
       'liquid pint': gal / 8, 'liquid pints': gal / 8, 'liquid quart': gal / 4, 'liquid quarts': gal / 4,
       'gallon': gal, 'gallons': gal}
MASS = {'grain': gr, 'grains': gr, 'apothecaries scruple': 20 * gr, 'apothecaries scruples': 20 * gr,
        'pennyweight': 24 * gr, 'pennyweights': 24 * gr, 'avoirdupois dram': lb / 256,
        'avoirdupois drams': lb / 256, 'apothecaries dram': 60 * gr, 'apothecaries drams': 60 * gr,
        'avoirdupois ounce': lb / 16, 'avoirdupois ounces': lb / 16, 'apothecaries ounce': 480 * gr,
        'troy ounce': 480 * gr, 'apothecaries or troy ounces': 480 * gr, 'apothecaries pound': 5760 * gr,
        'troy pound': 5760 * gr, 'apothecaries or troy pounds': 5760 * gr, 'avoirdupois pound': lb,
        'avoirdupois pounds': lb, 'milligram': F(1, 10**6), 'milligrams': F(1, 10**6), 'gram': F(1, 1000),
        'grams': F(1, 1000), 'kilogram': F(1), 'kilograms': F(1), 'short hundredweight': 100 * lb,
        'short hundredweights': 100 * lb, 'short ton': 2000 * lb, 'short tons': 2000 * lb,
        'long ton': 2240 * lb, 'long tons': 2240 * lb, 'metric ton': F(1000), 'metric tons': F(1000)}
PRES = {'pa': F(1), 'pascal (pa)': F(1), 'kpa': F(1000), 'kilopascal (kpa)': F(1000), 'mpa': F(10**6),
        'megapascal (mpa)': F(10**6), 'psi': lbf / inch**2, 'pound-force per square inch (psi)': lbf / inch**2,
        'mmhg': mmHg, 'millimeter of mercury': mmHg, 'inh2o': inH2O, 'inch of water': inH2O}

ALL = {}
for d in (LEN, AREA, VOL, MASS, PRES):
    ALL.update(d)

def norm(s):
    s = re.sub(r'_\[|\]_', '', s)
    s = re.sub(r'\^\{[^}]*\}', '', s)
    s = s.replace('\t', ' ').replace('=', ' ').replace('\xa0', ' ')
    s = re.sub(r'\s+', ' ', s).strip().lower()
    s = re.sub(r'^1 ', '', s)
    s = re.sub(r'\s*\(.*$', '', s) if not s.startswith('milliliters (') and not s.startswith('liters (') \
        and not s.startswith('pascal (') and not s.startswith('kilopascal (') and not s.startswith('megapascal (') \
        and not s.startswith('pound-force per square inch (psi)') and not s.startswith('apothecaries or') else s
    s = re.sub(r'\s*\(lbf/in\).*$', '', s)
    s = re.sub(r'\s*\((mm hg|in h2o).*$', '', s)
    s = re.sub(r',.*$', '', s).strip()
    if s.startswith('pound-force per square inch (psi)'): s = 'psi'
    return s

def unit(label):
    n = norm(label)
    for k in sorted(ALL, key=len, reverse=True):
        if n == k:
            return ALL[k], k
    raise KeyError(n)

def parse_cell(c):
    """Return (Fraction value, printed string, exact flag) or None."""
    raw = ' '.join(c)
    under = '_[' in raw
    s = re.sub(r'_\[|\]_', '', raw).replace('\xa0', ' ')
    s = re.sub(r'(?<=\d) (?=\d)', '', s).strip()
    m = re.fullmatch(r'(\d+(?:\.\d+)?)', s)
    if not m:
        return None
    return F(m.group(1)), m.group(1), under

T = json.load(open(sys.argv[1]))
res = []
for ti in range(20, 43):
    t = T[ti]
    rows = t['rows']
    hdr = rows[1]
    data_rows = rows[2:]
    survey_cols = {}
    if ti in (21, 26, 36):          # two-column intl/survey metric-equivalent tables
        data_rows = rows[3:]
    for r in data_rows:
        if len(r) < 2:
            continue
        label = ' '.join(r[0])
        for ci in range(1, len(r)):
            pc = parse_cell(r[ci])
            if pc is None:
                continue
            val, s, under = pc
            try:
                if ti in (21, 26, 36):
                    f = ft if ci == 1 else sft
                    nm = norm(label)
                    base = {'foot': 1, "cable’s length": 720, 'chain': 66, 'fathom': 6, 'furlong': 660,
                            'league': 15840, 'link': F(66, 100), 'mile': 5280, 'rod': F(33, 2)}
                    abase = {'square rod': F(33, 2)**2, 'square chain': 66**2, 'acre': 43560, 'square mile': 5280**2}
                    if ti == 21:
                        exact = base[nm] * f
                    elif ti == 26:
                        exact = abase[nm] * f**2
                    else:
                        exact = 43560 * f**3
                    colname = 'metres (intl ft)' if ci == 1 else 'metres (survey ft)'
                else:
                    a, an = unit(label)
                    b, bn = unit(' '.join(hdr[ci]))
                    exact = a / b
                    colname = bn
            except KeyError as e:
                res.append(dict(table=ti, row=label, col=ci, printed=s, status='no-model', err=str(e)))
                continue
            dec = len(s.split('.')[1]) if '.' in s else 0
            ulp = F(1, 10**dec)
            d = (val - exact) / ulp
            st = 'ok'
            if under:
                st = 'ok-exact' if val == exact else 'UNDERLINED-NOT-EXACT'
            else:
                if val == exact:
                    st = 'ok-exact-not-underlined'
                elif abs(d) > 1:
                    st = 'WRONG'
                elif abs(d) > F(1, 2):
                    st = 'ROUNDING'
            res.append(dict(table=ti, heading=t['heading'][:60], row=norm(label), col=colname, printed=s,
                            underlined=under, exact=str(exact), value=mpmath.nstr(mpmath.mpf(exact.numerator) / exact.denominator, 20),
                            err_ulp=float(d), status=st))
json.dump(res, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
import collections
print(collections.Counter(r['status'] for r in res))
for r in res:
    if r['status'] not in ('ok', 'ok-exact'):
        print(r['status'], r['table'], r['row'], '->', r.get('col'), 'printed', r['printed'], 'exact', r.get('value'), 'ulp', round(r.get('err_ulp', 0), 3), r.get('err', ''))
