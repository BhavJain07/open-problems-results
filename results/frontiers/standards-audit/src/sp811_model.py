"""Evaluate SP 811 Appendix B unit names/symbols to exact Q values.

evaluate(name_part) -> (Q, how) where how is 'symbol' or 'manual', or raises KeyError.
Non-derivable units (defined by measured data, e.g. inch of mercury at 60 F) return None.
"""
import re
from fractions import Fraction as F
from units import *  # noqa

ATOMS = {
    # SI and accepted
    'm': m, 'cm': m / 100, 'mm': m / 1000, 'km': 1000 * m, 'μm': m / 10**6, 'nm': m / 10**9,
    'fm': m / 10**15, 'kg': kg, 'g': g, 'mg': g / 1000, 's': s, 'ns': s / 10**9, 'min': minute,
    'h': hour, 'd': day, 'A': A, 'K': K, 'mol': mol, 'cd': cd, 'N': N, 'kN': 1000 * N,
    'mN': N / 1000, 'Pa': Pa, 'kPa': 1000 * Pa, 'MPa': 10**6 * Pa, 'J': J, 'MJ': 10**6 * J,
    'W': W, 'kW': 1000 * W, 'C': C, 'V': V, 'F': Fd, 'H': H, 'Ω': Ohm, 'S': Sie, 'T': T,
    'Wb': Wb, 'Bq': Bq, 'Gy': Gy, 'Sv': Sv, 'lx': lx, 'lm': lm, 'L': L, 'mL': L / 1000,
    'rad': rad, 'sr': sr, 'º': deg, 'ºC': degC_int,
    # customary
    'ft': ft, 'in': inch, 'yd': yd, 'mi': mi, 'lb': lb, 'oz': oz, 'gr': gr, 'lbf': lbf,
    'kgf': kgf, 'kp': kgf, 'gf': g * g_n, 'ozf': oz * g_n, 'kip': 1000 * lbf,
    'gal': gal, 'ºF': degF_int, 'ºR': degF_int, 'Btu_IT': Btu_IT, 'Btu_th': Btu_th,
    'cal_IT': cal_IT, 'cal_th': cal_th, 'calth': cal_th, 'kcal_th': 1000 * cal_th,
    'kcal_IT': 1000 * cal_IT, 'cal_15': F('4.1855') * J, 'cal_20': F('4.1819') * J,
    'hp': hp, 'slug': slug, 'psi': lbf / inch**2, 'ksi': 1000 * lbf / inch**2,
    'atm': atm, 'at': kgf / (m / 100)**2, 'bar': 10**5 * Pa, 'mbar': 100 * Pa,
    'Torr': atm / 760, 'cmHg': 10 * mmHg, 'mmHg': mmHg, 'inHg': mmHg * F('25.4'),
    'ftHg': mmHg * F('304.8'), 'cmH2O': 10 * mmH2O, 'mmH2O': mmH2O, 'inH2O': mmH2O * F('25.4'),
    'ftH2O': mmH2O * F('304.8'), 'dyn': F(1, 10**5) * N, 'erg': F(1, 10**7) * J,
    'eV': e_2006 * V, 'P': Pa * s / 10, 'cP': Pa * s / 1000, 'St': m**2 / s / 10**4,
    'cSt': m**2 / s / 10**6, 'Gal': m / s**2 / 100, 'g_n': g_n,
    'Å': m / 10**10, 'μ': m / 10**6, 'a': 100 * m**2, 'ha': 10**4 * m**2, 'b': m**2 / 10**28,
    'bu': bu, 'pk': bu / 4, 'dry qt': bu / 32, 'dry pt': bu / 64, 'liq qt': gal / 4,
    'liq pt': gal / 8, 'gi': gal / 32, 'fl oz': gal / 128, 'bbl': 42 * gal,
    'Ci': F('3.7e10') * Bq, 'R': F('2.58e-4') * C / kg, 'rem': Sv / 100,
    'Oe': 1000 / (4 * PI) * A / m, 'Gi': 10 / (4 * PI) * A, 'Mx': Wb / 10**8, 'Gs': T / 10**4,
    'G': T / 10**4, 'γ': T / 10**9, 'Bi': 10 * A, 'Fr': (1 / c_light) * F(1, 10) * C * (m / s),
    'D': F(1, 10**21) * C * m * s / m * (1 / c_light), 'ph': 10**4 * lx, 'sb': 10**4 * cd / m**2,
    'st': m**3, 'r': 2 * PI * rad, 'rpm': 2 * PI * rad / minute, 'gon': PI * rad / 200,
    "'": deg / 60, '"': deg / 3600, 'ua': F('1.49597870691e11') * m, 'l.y.': None, 'pc': None,
    'ch': 66 * ft_us, 'rd': F(33, 2) * ft_us, 'AT': None, 't': 1000 * kg, 'Ci_': None,
    'mpg': mi / gal, 'gpm': gal / minute, 'Bi_': None, 'kcal': None,
    'kW·h': None, 'W·h': None, 'dwt': dwt, 'Ω': Ohm, 'Ω': Ohm,
}

# word-level hints that override symbol atoms
def context_atoms(name):
    at = dict(ATOMS)
    low = name.lower()
    if 'imperial' in low:
        at['gal'] = gal_imp
        at['gi'] = gal_imp / 32
        at['fl oz'] = gal_imp / 160
    if 'troy' in low:
        at['oz'] = oz_troy
        at['lb'] = lb_troy
    if 'survey' in low:
        at['ft'] = ft_us
        at['mi'] = mi_us
    if 'kayser' in low:
        at['K'] = 100 / m
    if 'debye' in low:
        at['D'] = F(1, 10**21) / c_light * C * m * (m / s)
    if 'roentgen' in low:
        at['R'] = F('2.58e-4') * C / kg
    if 'statcoulomb' in low or 'franklin' in low:
        at['Fr'] = F(1, 10) / c_light * C * m / s
    return at


def norm_sym(sym):
    s = sym
    s = s.replace('^{!}^{1}', '^{-1}').replace('−^{1}', '^{-1}').replace('^{−}^{1}', '^{-1}').replace('!', '-')
    s = re.sub(r'_\{(\w+)\}', r'_\1', s)
    s = s.replace('_{th ·}', '_th·').replace('_{t}h', '_th')
    s = s.replace('H_2O', 'H2O')
    s = s.replace('·', ' · ').replace('/', ' / ').replace('(', ' ( ').replace(')', ' ) ')
    s = s.replace('[', ' ( ').replace(']', ' ) ')
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def tokenize(s):
    toks = []
    for w in s.split(' '):
        if not w:
            continue
        mm = re.match(r'^(.*?)\^\{(-?\d+)\}$', w)
        if mm and mm.group(1):
            toks.append(mm.group(1)); toks.append(('^', int(mm.group(2))))
        elif mm:
            toks.append(('^', int(mm.group(2))))
        else:
            toks.append(w)
    # merge two-word atoms
    out, i = [], 0
    while i < len(toks):
        if isinstance(toks[i], str) and i + 1 < len(toks) and isinstance(toks[i + 1], str) \
                and toks[i] + ' ' + toks[i + 1] in ('dry qt', 'dry pt', 'liq qt', 'liq pt', 'fl oz'):
            out.append(toks[i] + ' ' + toks[i + 1]); i += 2
        else:
            out.append(toks[i]); i += 1
    return out


def parse(tokens, at):
    pos = [0]

    def peek():
        return tokens[pos[0]] if pos[0] < len(tokens) else None

    def eat():
        t = tokens[pos[0]]; pos[0] += 1; return t

    def factor():
        t = eat()
        if t == '(':
            v = expr()
            assert eat() == ')'
        elif isinstance(t, str) and re.fullmatch(r'\d+(\.\d+)?', t):
            v = Q(F(t))
        else:
            if t not in at or at[t] is None:
                raise KeyError(t)
            v = at[t]
        if isinstance(peek(), tuple):
            v = v ** eat()[1]
        return v

    def product():
        v = factor()
        while peek() not in (None, ')', '/'):
            if peek() == '·':
                eat()
            v = v * factor()
        return v

    def expr():
        v = product()
        if peek() == '/':
            eat()
            v = v / product()
        return v

    v = expr()
    if pos[0] != len(tokens):
        raise ValueError('trailing tokens %r' % tokens[pos[0]:])
    return v


# units given without a parsable symbol: exact definitions (or None = measured/ill-defined)
MANUAL = {
    'abampere': 10 * A, 'abcoulomb': 10 * C, 'abfarad': 10**9 * Fd, 'abhenry': H / 10**9,
    'abmho': 10**9 * Sie, 'abohm': Ohm / 10**9, 'abvolt': V / 10**8,
    'statampere': F(1, 10) / c_light * A * m / s, 'statcoulomb': F(1, 10) / c_light * C * m / s,
    'statfarad': F(10**5) / c_light**2 * Fd * m**2 / s**2,
    'stathenry': c_light**2 / F(10**5) * H * s**2 / m**2,
    'statmho': F(10**5) / c_light**2 * Sie * m**2 / s**2,
    'statohm': c_light**2 / F(10**5) * Ohm * s**2 / m**2,
    'statvolt': c_light * F(1, 10**6) * V * s / m,
    'acre (based on U.S. survey foot)': 43560 * ft_us**2,
    'acre foot (based on U.S. survey foot)': 43560 * ft_us**3,
    'acre-foot (based on U.S. survey foot)': 43560 * ft_us**3,
    'barrel [for petroleum, 42 gallons (U.S.)](bbl)': 42 * gal,
    'calorie (cal) (mean)': F('4.19002') * J, 'calorie (mean) (cal)': F('4.19002') * J,
    'calorie (mean), kilogram (nutrition)': F('4190.02') * J,
    'calorie_{IT}, kilogram (nutrition)': 1000 * cal_IT,
    'calorie_{th}, kilogram (nutrition)': 1000 * cal_th,
    'kilocalorie (mean) (kcal)': F('4190.02') * J,
    'carat, metric': F(2, 10**4) * kg, 'circular mil': PI / 4 * (inch / 1000)**2,
    'clo': F('0.155') * m**2 * K / W,  # ASHRAE: 1 clo = 0.155 m2 K/W (rounded definition)
    'cord (128 ft^{3})': 128 * ft**3, 'cup (U.S.)': gal / 16, 'tablespoon': gal / 256,
    'teaspoon': gal / 768, 'day (sidereal)': F('86164.09054') * s,
    'hour (sidereal)': F('86164.09054') / 24 * s, 'minute (sidereal)': F('86164.09054') / 1440 * s,
    'second (sidereal)': F('86164.09054') / 86400 * s,
    'year (365 days)': 365 * day, 'year (sidereal)': None, 'year (tropical)': None,
    'denier': g / (9000 * m), 'tex': g / (1000 * m),
    'faraday (based on carbon 12)': Faraday_2006 * mol,
    'fathom (based on U.S. survey foot)': 6 * ft_us, 'fermi': m / 10**15,
    'foot poundal': ft * poundal, 'poundal': poundal, 'poundal per square foot': poundal / ft**2,
    'poundal second per square foot': poundal * s / ft**2,
    'footcandle': lm / ft**2, 'footlambert': cd / ft**2 / PI, 'lambert': 10**4 * cd / m**2 / PI,
    'horsepower (U.K.)': None, 'horsepower (boiler)': None, 'horsepower (electric)': 746 * W,
    'horsepower (metric)': 75 * kgf * m / s, 'horsepower (water)': None,
    'hundredweight (long, 112 lb)': 112 * lb, 'hundredweight (short, 100 lb)': 100 * lb,
    'kip (1 kip = 1000 lbf)': 1000 * lbf, 'kip (1 kip =1 000 lbf)': 1000 * lbf,
    'knot (nautical mile per hour)': 1852 * m / hour, 'mile, nautical': 1852 * m,
    'light year (l.y.)': c_light * F(36525, 100) * day,
    'mho': Sie, 'microinch': inch / 10**6, 'mil (0.001 in)': inch / 1000, 'mil': inch / 1000,
    'mil (angle)': 2 * PI * rad / 6400, 'ohm circular-mil per foot': Ohm * PI / 4 * (inch / 1000)**2 / ft,
    'parsec (pc)': None, 'perm (0 ºC)': None, 'perm (23 ºC)': None, 'perm inch (0 ºC)': None,
    'perm inch (23 ºC)': None,
    'pica (computer) (1/6 in)': inch / 6, 'point (computer) (1/72 in)': inch / 72,
    'point (printer’s)': F('0.013837') * inch, 'pica (printer’s)': 12 * F('0.013837') * inch,
    'rhe': 10 / (Pa * s), 'shake': s / 10**8, 'kilowatt hour (kW · h)': 1000 * W * hour,
    'watt hour (W · h)': W * hour, 'watt second (W · s)': W * s,
    'therm (EC)': F('105506000') * J, 'therm (U.S.)': F('105480400') * J,
    'ton of TNT (energy equivalent)': 10**9 * cal_th,
    'ton of refrigeration (12 000 Btu_{IT} / h)': 12000 * Btu_IT / hour,
    'ton, assay (AT)': 2000 * lb / oz_troy * g / 1000, 'ton, long (2240 lb)': 2240 * lb,
    'ton, long, per cubic yard': 2240 * lb / yd**3, 'ton, metric (t)': 1000 * kg,
    'ton, register': 100 * ft**3, 'ton, short (2000 lb)': 2000 * lb,
    'ton, short, per cubic yard': 2000 * lb / yd**3, 'ton, short, per hour': 2000 * lb / hour,
    'ton-force (2000 lbf)': 2000 * lbf, 'unit pole': 4 * PI / 10**8 * Wb,
    'quad (10^{15} Btu_{IT})': 10**15 * Btu_IT,
    'gauss (Gs, G)': T / 10**4, 'mil (angle) ': None,
    'British thermal unit (mean) (Btu)': None, 'British thermal unit (39 ºF) (Btu)': None,
    'British thermal unit (59 ºF) (Btu)': None, 'British thermal unit (60 ºF) (Btu)': None,
    'centimeter of mercury (0 ºC)': None, 'centimeter of water (4 ºC)': None,
    'foot of water (39.2 ºF)': None, 'inch of mercury (32 ºF)': None,
    'inch of mercury (60 ºF)': None, 'inch of water (39.2 ºF)': None, 'inch of water (60 ºF)': None,
    'darcy': None, 'gamma (γ)': T / 10**9, 'kayser (K)': 100 / m,
    'debye (D)': F(1, 10**21) / c_light * C * m * (m / s),
    'stere (st)': m**3, 'gon (also called grade) (gon)': PI * rad / 200,
    'revolution (r)': 2 * PI * rad, 'roentgen (R)': F('2.58e-4') * C / kg,
    'rad (absorbed dose) (rad)': Gy / 100, 'pound-force per pound (lbf/lb) (thrust to mass ratio)': g_n,
    'pound-force per pound (lbf / lb) (thrust to mass ratio)': g_n,
    'astronomical unit (ua)': F('1.49597870691e11') * m,
    'pound per square inch (not pound-force) (lb / in^{2})': lb / inch**2,
    'franklin (Fr)': F(1, 10) / c_light * C * m / s,
    'gallon (U.S.) per minute (gpm)(gal / min)': gal / minute,
    'gallon (U.S.) per minute (gpm) (gal / min)': gal / minute,
    'gallon (U.S.) per minute (gpm) (gal / min': gal / minute,
    'mile per gallon (U.S.) (mpg) (mi / gal)': mi / gal,
    'pound-force per square inch (psi) (lbf/in^{2})': lbf / inch**2,
    'pound-force per square inch (psi) (lbf / in^{2})': lbf / inch**2,
    'psi (pound-force per square inch) (lbf / in^{2})': lbf / inch**2,
    'kip per square inch (ksi) (kip / in^{2})': 1000 * lbf / inch**2,
    'revolution per minute (rpm) (r / min)': 2 * PI * rad / minute,
    'rpm (revolution per minute) (r / min)': 2 * PI * rad / minute,
    'horsepower (550 ft · lbf / s) (hp)': hp, 'horsepower (550 ft · lbf / s)': hp,
    'kilopond (kilogram-force) (kp)': kgf, 'degree (angle) ( º )': deg, 'degree ( º )': deg,
    'minute (angle) (\')': deg / 60, 'second (angle) (")': deg / 3600,
    "minute (')": deg / 60, 'second (")': deg / 3600,
    'degree Celsius (ºC)': K, 'degree Celsius (temperature interval) (ºC)': K,
    'degree Fahrenheit (temperature interval) (ºF)': degF_int,
    'degree Fahrenheit (temperature interval)(ºF)': degF_int,
    'degree Rankine (temperature interval) (ºR)': degF_int,
    'liter (L)': L, 'tonne (called “metric ton” in U.S.) (t)': 1000 * kg,
    'year (365 days)': 365 * day, 'hour (h)': hour, 'day (d)': day, 'minute (min)': minute,
    'ampere hour (A·h)': A * hour, 'ampere hour (A · h)': A * hour,
    'pound (troy or apothecary) (lb)': lb_troy, 'ounce (troy or apothecary) (oz)': oz_troy,
    'langley (calth / cm^{2})': cal_th / (m / 100)**2, 'langley (cal_{th} / cm^{2})': cal_th / (m / 100)**2,
    'curie (Ci)': F('3.7e10') * Bq, 'rem (rem)': Sv / 100,
    'calorie_{th} per square centimeter second cal_{th} / (cm^{2}· s)])': cal_th / ((m / 100)**2 * s),
}


def clean_name(p):
    p = re.sub(r'(?<!10)\^\{(?:[5-9]|[1-9]\d)\}', '', p)        # footnote markers (exponents are < 5)
    p = re.sub(r'\s+', ' ', p).strip().rstrip('.').strip()
    return p


HEADINGS = re.compile(r'^(?:[A-Z][A-Z ,()—\-]+(?:\([^)]*\))?\s+)+')


def strip_heading(p):
    # B.9 headings are upper case words, sometimes with "(see ...)" / "(includes ...)"
    q = re.sub(r'^(?:[A-Z][A-Z,]*(?:\s+(?:and|or|of|[A-Z][A-Z,]*|\((?:see|includes|that is)[^)]*\)|—\s*see\s+[A-Z ]+\)?))*\s+)+', '', p)
    subheads = ['Coefficient of Heat Transfer', 'Density of Heat Flow Rate', 'Density of Heat',
                'Fuel Consumption', 'Heat Capacity and Entropy', 'Heat Flow Rate',
                'Specific Heat Capacity and Specific Entropy', 'Thermal Conductivity',
                'Thermal Diffusivity', 'Thermal Insulance', 'Thermal Resistivity', 'Thermal Resistance']
    for sh in subheads:
        if q.startswith(sh + ' '):
            q = q[len(sh) + 1:]
            break
    return q


def evaluate(part):
    import unicodedata
    part = part.replace('\u2126', '\u03a9')
    for a, b in (('(J / (kg · K)]', '[J / (kg · K)]'), ('[(Btu_{IT}/ (ft^{2}· ', '[Btu_{IT}/ (ft^{2}· '),
                 ('second cal_{th} / (cm^{2}· s)]', 'second [cal_{th} / (cm^{2}· s)]')):
        part = part.replace(a, b)
    mm = re.search(r'(?:EMU|ESU) of .*\((\w+)\)\s*$', part)
    if mm and mm.group(1) in MANUAL:
        return MANUAL[mm.group(1)], 'manual', part
    name = clean_name(strip_heading(part))
    name = name.replace('Ω', 'Ω')
    name = re.sub(r'\^\{!\}\^\{1\}', '^{-1}', name).replace('m−^{1}', 'm^{-1}')
    if name.count('(') > name.count(')'):
        name = name + ')'
    if name in MANUAL:
        return MANUAL[name], 'manual', name
    mm = re.match(r'^(?:EMU|ESU) of .*\((\w+)\)$', name)
    if mm and mm.group(1) in MANUAL:
        return MANUAL[mm.group(1)], 'manual', name
    if name in ('degree centigrade (temperature interval)', 'degree centigrade'):
        return K, 'manual', name
    mm = re.search(r'\(([^()]*)\)\^\{(-?\d+)\}$', name)
    if mm:
        at = context_atoms(name)
        return parse(tokenize(norm_sym(mm.group(1))), at) ** int(mm.group(2)), 'symbol:' + mm.group(0), name
    # symbol: last (...) or [...] group
    mm = re.search(r'([\(\[])([^()\[\]]*(?:[\(\[][^()\[\]]*[\)\]][^()\[\]]*)*)[\)\]]\s*$', name)
    if not mm:
        raise KeyError('no symbol: ' + name)
    sym = mm.group(2)
    at = context_atoms(name)
    toks = tokenize(norm_sym(sym))
    return parse(toks, at), 'symbol:' + sym, name
