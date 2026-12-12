"""Exact internal-consistency checks on cached CRT tables.

All arithmetic is in fractions.Fraction on the stored decimal strings.

Tolerance (stated and justified in RESULT.md):
  A stored value is either an IEEE double printed in shortest round-trip form, or a value
  that the reporting tool printed with 15 significant digits. So every stored string s stands for a
  true value within rep(s) of it:
      rep(s) = 0.5 * 10^(e - 14)      if s has >= 15 significant digits (15-digit rounding)
      rep(s) = |s| * 2^-52            otherwise (double representation; generous)
  A sum of n doubles computed in floating point has absolute error <= (n-1) * 2^-53 * sum|x_i|.
  An identity  T = sum c_i x_i  is reported as INCONSISTENT only if
      |T - sum c_i x_i| > tol = rep(T) + sum |c_i| rep(x_i) + (n+1) * 2^-52 * (|T| + sum |c_i x_i|)
  Differences within tol are attributed to floating-point / 15-digit display and are not findings.
Notation keys (NO, NE, NA, IE, C, ...) count as 0 in sums.
"""
import json
import math
import os
import re
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cache  # noqa
import xlsx  # noqa

U = F(1, 2 ** 52)
KEYS = {'NO', 'NE', 'NA', 'IE', 'C', 'NE1', 'FX'}
GWP = {'AR5': {'CO2': 1, 'CH4': 28, 'N2O': 265, 'SF6': 23500, 'NF3': 16100},
       'AR4': {'CO2': 1, 'CH4': 25, 'N2O': 298, 'SF6': 22800, 'NF3': 17200},
       'SAR': {'CO2': 1, 'CH4': 21, 'N2O': 310, 'SF6': 23900, 'NF3': None}}
NUMRE = re.compile(r'^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$')
COMMARE = re.compile(r'^[+-]?(?:\d+|\d{1,3}(?:\.\d{3})+),\d+$')  # 1,69 or 2.542,25


def sig_digits(s):
    m = s.lstrip('+-').lower().split('e')[0].replace('.', '').lstrip('0')
    return len(m)


def rep(s, v):
    if v == 0:
        return F(0)
    if sig_digits(s) >= 15:
        e = math.floor(math.log10(abs(float(v))))
        return F(1, 2) * F(10) ** (e - 14)
    return abs(v) * U


class Cell:
    __slots__ = ('kind', 'text', 'val', 'r')

    def __init__(self, kind, text):
        self.kind, self.text = kind, text.strip() if isinstance(text, str) else text
        self.val, self.r = None, F(0)
        t = self.text
        if kind == 's' and COMMARE.match(t or ''):
            tt = t.replace('.', '').replace(',', '.')
            self.val = F(tt)
            self.r = rep(tt, self.val)
            self.kind = 'nsc'  # number stored as text with decimal comma
            return
        if kind == 'n' or (kind == 's' and NUMRE.match(t or '')):
            try:
                self.val = F(t)
                self.r = rep(t, self.val)
            except Exception:
                self.val = None
            if kind == 's' and self.val is not None:
                self.kind = 'ns'  # number stored as text

    @property
    def num(self):
        return self.val is not None

    @property
    def is_key(self):
        if self.val is not None or not self.text:
            return False
        parts = [p.strip() for p in self.text.replace(';', ',').split(',')]
        return all(p in KEYS for p in parts)

    @property
    def v(self):
        return self.val if self.val is not None else F(0)


CODE = re.compile(r'^\s*(\d{1,2}(?![\d])(?:\.(?:[A-Z](?![A-Za-z0-9])|\d{1,2}(?![\d])|[a-z]{1,4}(?![A-Za-z])))*)\.?(?=\s|$|[A-Z(])')


def code_of(label):
    if not label:
        return None
    lab = label.strip()
    low = lab.lower()
    if low.startswith('total (net emissions)') or low.startswith('total national emissions'):
        return 'T'
    if low.startswith('total energy'):
        return '1'
    m = CODE.match(lab)
    if not m:
        return None
    c = re.sub(r'\s+', '', m.group(1))
    return c


def parent(code):
    if code == 'T':
        return None
    if '.' not in code:
        return 'T'
    return code.rsplit('.', 1)[0]


class Sheet:
    def __init__(self, name, cells):
        self.name = name
        self.c = {k: Cell(*v) for k, v in cells.items()}
        self.rows = sorted(set(r for r, _ in self.c))
        self.dups = set()

    def label(self, r):
        x = self.c.get((r, 2))
        return x.text if x and isinstance(x.text, str) else ''

    def get(self, r, c):
        return self.c.get((r, c))

    def header(self, c, rows=range(5, 10)):
        return ' '.join(self.c[(r, c)].text for r in rows if (r, c) in self.c and isinstance(self.c[(r, c)].text, str)
                        and not self.c[(r, c)].num and not self.c[(r, c)].is_key).strip()

    def code_rows(self, stop_at_memo=True, first=8):
        """map code -> row (first occurrence); stop at memo/footnote section"""
        out = {}
        for r in self.rows:
            if r < first:
                continue
            lab = self.label(r)
            low = lab.lower()
            if stop_at_memo and ('memo item' in low):
                out.setdefault('__memo__', r)
            if re.match(r'^\(\d+\)', lab.strip()) or low.startswith('note:') or low.startswith('documentation box'):
                break
            cd = code_of(lab)
            if cd and cd not in out:
                out[cd] = r
            elif cd and cd in out:
                self.dups.add(cd)  # e.g. Option A / Option B rows reuse codes
        return out


class Finder:
    def __init__(self, party, sub, year, meta):
        self.ctx = dict(party=party, sub=sub, year=year, file=meta.get('file'), key=meta.get('key'))
        self.out = []
        self.nchecks = 0
        from collections import Counter
        self.skipped = Counter()

    def identity(self, check, sheet, tcell, tref, terms, label='', gas=None, gwp=1, note=''):
        """terms: list of (coef, Cell, ref). Return finding or None."""
        self.nchecks += 1
        T = tcell.v
        S = sum((F(c) * x.v for c, x, _ in terms), F(0))
        tol = tcell.r + sum((abs(F(c)) * x.r for c, x, _ in terms), F(0)) + \
            (len(terms) + 1) * U * (abs(T) + sum((abs(F(c) * x.v) for c, x, _ in terms), F(0)))
        d = T - S
        if abs(d) <= tol:
            return None
        f = dict(self.ctx, check=check, sheet=sheet, cell=tref, label=label, gas=gas,
                 reported=tcell.text, computed=str(S), computed_float=float(S),
                 diff=str(d), diff_float=float(d), diff_co2e=float(d * gwp), tol=float(tol),
                 rel=float(abs(d) / abs(T)) if T else None,
                 total_is_key=tcell.is_key, total_kind=tcell.kind,
                 terms=[[str(c), x.text, ref, x.kind] for c, x, ref in terms], note=note)
        self.out.append(f)
        return f

    def flag(self, check, sheet, tref, label, value, note, co2e=None, gas=None, extra=None):
        self.nchecks += 1
        f = dict(self.ctx, check=check, sheet=sheet, cell=tref, label=label, gas=gas, reported=value,
                 note=note, diff_co2e=co2e)
        if extra:
            f.update(extra)
        self.out.append(f)


def ref(sheet, r, c):
    return '%s!%s%d' % (sheet, xlsx.num2col(c), r)


def numeric_cols(sh, rows):
    cols = set()
    for r in rows:
        for (rr, c), x in sh.c.items():
            if rr == r and c > 2 and (x.num or x.is_key):
                cols.add(c)
    return sorted(cols)


def gas_of_header(h):
    h = h.replace('_x000d_', ' ').replace('\n', ' ')
    hu = h.upper().replace(' ', '')
    for g in ['CO2', 'CH4', 'N2O', 'HFC', 'PFC', 'UNSPECIFIED', 'SF6', 'NF3', 'NOX', 'CO', 'NMVOC', 'SOX', 'TOTAL']:
        if g == 'CO' and (hu.startswith('CO2') or 'CO2' in hu[:6]):
            continue
        if g == 'CO2' and hu.startswith('CO2'):
            return 'CO2'
        if g == 'CO2' and 'NETCO2' in hu:
            return 'CO2'
        if hu.startswith(g) or (g in ('HFC', 'PFC', 'UNSPECIFIED', 'TOTAL', 'SF6', 'NF3', 'CH4', 'N2O') and g in hu[:14]):
            return g
    return None


# ---------------------------------------------------------------- hierarchy checks
ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii']


def contiguous(ch):
    last = [c.rsplit('.', 1)[-1] if '.' in c else c for c in ch]
    if all(x.isdigit() for x in last):
        v = sorted(int(x) for x in last)
        return v == list(range(v[0], v[0] + len(v))) and v[0] in (1, 0)
    if all(len(x) == 1 and x.isalpha() for x in last):
        v = sorted(ord(x.lower()) for x in last)
        return v == list(range(ord('a'), ord('a') + len(v)))
    if all(x in ROMAN for x in last):
        v = sorted(ROMAN.index(x) for x in last)
        return v == list(range(len(v)))
    return True


def hierarchy(fd, sh, cols, gases, units, gwps, skip_codes=()):
    rows = sh.code_rows()
    memo_row = rows.pop('__memo__', None)
    codes = {c: r for c, r in rows.items() if not (memo_row and r > memo_row)}
    children = {}
    for c in codes:
        p = parent(c)
        if p in codes:
            children.setdefault(p, []).append(c)
    for p, ch in children.items():
        if p in skip_codes:
            continue
        # structural guards: skip parents whose children are ambiguous (codes reused under
        # Option A/B) or whose child numbering has a gap (a child row absent from the table)
        if p in sh.dups or any(c in sh.dups for c in ch):
            fd.skipped['dup-codes'] += 1
            continue
        if not contiguous(ch):
            fd.skipped['child-gap'] += 1
            continue
        pr = codes[p]
        for col in cols:
            t = sh.get(pr, col)
            if t is None:
                continue
            terms = []
            for c in ch:
                x = sh.get(codes[c], col)
                if x is not None and (x.num or x.is_key):
                    terms.append((1, x, ref(sh.name, codes[c], col)))
            if not terms:
                continue
            if not t.num and not t.is_key:
                continue
            if not t.num and all(not x.num for _, x, _ in terms):
                continue
            g = gases.get(col)
            fd.identity('sum:' + sh.name, sh.name, t, ref(sh.name, pr, col), terms,
                        label='%s = sum(%s) [%s]' % (p, ','.join(ch), g), gas=g,
                        gwp=gwps.get(col, 1))


def row_total_gwp(fd, sh, totcol, gascols, gwpset, label_rows=None):
    """Total CO2e column = sum gas * GWP (mass columns) + CO2e columns."""
    codes = sh.code_rows()
    memo = codes.pop('__memo__', None)
    for cd, r in codes.items():
        t = sh.get(r, totcol)
        if t is None or not (t.num or t.is_key):
            continue
        terms = []
        for col, (g, mult) in gascols.items():
            x = sh.get(r, col)
            if x is not None and (x.num or x.is_key):
                terms.append((mult, x, ref(sh.name, r, col)))
        if not terms:
            continue
        if not t.num and all(not x.num for _, x, _ in terms):
            continue
        fd.identity('gwp-row:' + sh.name, sh.name, t, ref(sh.name, r, totcol), terms,
                    label='%s total CO2e = sum(gas x GWP %s)' % (cd, gwpset), gas='TOTAL')


def first_code_row(sh):
    for r in sh.rows:
        if r >= 5 and code_of(sh.label(r)):
            return r
    return 10


def header_map(sh, hdr_rows=None):
    if hdr_rows is None:
        r0 = first_code_row(sh)
        hdr_rows = range(max(4, r0 - 4), r0)
    g = {}
    for c in range(3, 60):
        h = sh.header(c, hdr_rows)
        if h:
            gg = gas_of_header(h)
            if gg:
                g[c] = gg
    return g


MASS_TABLES = ['Summary1', 'Table1', 'Table2(I)', 'Table3', 'Table4', 'Table5']


def infer_gwp(sh1, sh2):
    """infer CH4/N2O GWP from Summary1 (kt) vs Summary2 (CO2e) total rows."""
    r1 = sh1.code_rows().get('T')
    r2 = sh2.code_rows().get('T')
    if not r1 or not r2:
        return None, {}
    g1, g2 = header_map(sh1), header_map(sh2)
    inv1 = {v: k for k, v in g1.items()}
    inv2 = {v: k for k, v in g2.items()}
    ratios = {}
    for gas in ['CH4', 'N2O', 'SF6', 'NF3']:
        if gas in inv1 and gas in inv2:
            a, b = sh1.get(r1, inv1[gas]), sh2.get(r2, inv2[gas])
            if a and b and a.num and b.num and a.v != 0:
                ratios[gas] = float(b.v / a.v)
    best = None
    for nm, s in GWP.items():
        ok = all(s.get(g) and abs(ratios[g] / s[g] - 1) < 1e-6 for g in ratios if g in ('CH4', 'N2O'))
        if ok and ratios:
            best = nm
            break
    return best, ratios


def check_file(party, sub, year, meta, raw, gwpset_out):
    fd = Finder(party, sub, year, meta)
    sh = {n: Sheet(n, c) for n, c in raw.items()}
    s1, s2 = sh.get('Summary1'), sh.get('Summary2')
    gset, ratios = (None, {})
    if s1 and s2:
        gset, ratios = infer_gwp(s1, s2)
    gwpset_out.update(dict(gwp=gset, ratios=ratios))
    G = GWP[gset or 'AR5']
    # ---- per-table hierarchy (mass tables + Summary2)
    for nm in MASS_TABLES + ['Summary2']:
        if nm not in sh:
            continue
        t = sh[nm]
        hm = header_map(t)
        cols = [c for c in hm if hm[c] not in (None,)]
        gw = {}
        for c, g in hm.items():
            if nm == 'Summary2':
                gw[c] = 1
            else:
                gw[c] = G.get(g, 1) if g in ('CH4', 'N2O', 'SF6', 'NF3', 'CO2') else (1 if g in ('HFC', 'PFC', 'UNSPECIFIED', 'TOTAL') else 0)
        hierarchy(fd, t, cols, hm, None, gw)
        # GWP row totals
        if nm == 'Summary2':
            tot = [c for c, g in hm.items() if g == 'TOTAL']
            gc = {c: (g, 1) for c, g in hm.items() if g in ('CO2', 'CH4', 'N2O', 'HFC', 'PFC', 'UNSPECIFIED', 'SF6', 'NF3')}
        else:
            tot = [c for c, g in hm.items() if g == 'TOTAL']
            gc = {}
            for c, g in hm.items():
                if g in ('CO2', 'CH4', 'N2O', 'SF6', 'NF3'):
                    gc[c] = (g, G[g])
                elif g in ('HFC', 'PFC', 'UNSPECIFIED'):
                    gc[c] = (g, 1)
        if tot and gc:
            row_total_gwp(fd, t, tot[0], gc, gset or 'AR5')
    # ---- Summary1 vs Summary2 (gas x GWP), and Summary1 vs sectoral tables
    if s1 and s2:
        h1, h2 = header_map(s1), header_map(s2)
        c1, c2 = s1.code_rows(), s2.code_rows()
        inv1 = {}
        for c, g in h1.items():
            inv1.setdefault(g, c)
        inv2 = {}
        for c, g in h2.items():
            inv2.setdefault(g, c)
        for cd, r2 in c2.items():
            if cd == '__memo__' or cd not in c1:
                continue
            r1 = c1[cd]
            for g in ('CO2', 'CH4', 'N2O', 'HFC', 'PFC', 'UNSPECIFIED', 'SF6', 'NF3', 'TOTAL'):
                if g not in inv1 or g not in inv2:
                    continue
                a, b = s1.get(r1, inv1[g]), s2.get(r2, inv2[g])
                if a is None or b is None or not (a.num or b.num):
                    continue
                mult = G.get(g, 1) if g in ('CH4', 'N2O', 'SF6', 'NF3') else 1
                fd.identity('S2=S1xGWP', 'Summary2', b, ref('Summary2', r2, inv2[g]),
                            [(mult, a, ref('Summary1', r1, inv1[g]))],
                            label='%s %s: Summary2 = %s x Summary1' % (cd, g, mult), gas=g)
        for nm in ['Table1', 'Table2(I)', 'Table3', 'Table4', 'Table5']:
            if nm not in sh:
                continue
            t = sh[nm]
            ht = header_map(t)
            ct = t.code_rows()
            invt = {}
            for c, g in ht.items():
                invt.setdefault(g, c)
            for cd, rt in ct.items():
                if cd == '__memo__' or cd not in c1 or cd == 'T':
                    continue
                r1 = c1[cd]
                for g in ('CO2', 'CH4', 'N2O', 'HFC', 'PFC', 'UNSPECIFIED', 'SF6', 'NF3', 'TOTAL'):
                    if g not in invt or g not in inv1:
                        continue
                    a, b = t.get(rt, invt[g]), s1.get(r1, inv1[g])
                    if a is None or b is None or not (a.num or b.num):
                        continue
                    mult = G.get(g, 1) if g in ('CH4', 'N2O', 'SF6', 'NF3') else 1
                    fd.identity('S1=sector', 'Summary1', b, ref('Summary1', r1, inv1[g]),
                                [(1, a, ref(nm, rt, invt[g]))],
                                label='%s %s: Summary1 = %s' % (cd, g, nm), gas=g, gwp=mult)
        # ---- national totals with/without LULUCF (Summary2 bottom block)
        tot_rows = {}
        for r in s2.rows:
            for c in range(2, 15):
                x = s2.get(r, c)
                if x and isinstance(x.text, str) and x.text.lower().startswith('total co2 equivalent emissions'):
                    tot_rows[x.text.lower().replace('\n', ' ').strip()] = r
        tc = inv2.get('TOTAL')
        if tc and tot_rows:
            def val(key_sub, excl=()):
                for k, r in tot_rows.items():
                    if key_sub in k and not any(e in k for e in excl):
                        for c in range(tc, tc + 3):
                            x = s2.get(r, c)
                            if x and (x.num or x.is_key):
                                return x, ref('Summary2', r, c)
                return None, None
            wo, wo_ref = val('without land', ('indirect',))
            wi, wi_ref = val('with land', ('without', 'indirect'))
            lulucf_r = c2.get('4')
            tr = c2.get('T')
            if wi and tr:
                fd.identity('totals', 'Summary2', wi, wi_ref, [(1, s2.get(tr, tc), ref('Summary2', tr, tc))],
                            label='Total with LULUCF = Total (net emissions)', gas='TOTAL')
            if wi and wo and lulucf_r:
                x4 = s2.get(lulucf_r, tc)
                if x4:
                    fd.identity('totals', 'Summary2', wi, wi_ref, [(1, wo, wo_ref), (1, x4, ref('Summary2', lulucf_r, tc))],
                                label='Total with LULUCF = without LULUCF + sector 4', gas='TOTAL')
            if wo and tr:
                terms = []
                for cd in ['1', '2', '3', '5', '6']:
                    if cd in c2 and s2.get(c2[cd], tc):
                        terms.append((1, s2.get(c2[cd], tc), ref('Summary2', c2[cd], tc)))
                fd.identity('totals', 'Summary2', wo, wo_ref, terms,
                            label='Total without LULUCF = sectors 1+2+3+5+6', gas='TOTAL')
    # ---- Table1.A(a): fuel blocks, IEF, physical plausibility
    fuel_checks(fd, sh, G)
    ra_sa(fd, sh)
    negatives(fd, sh)
    return fd


FUELS = ['liquid fuels', 'solid fuels', 'gaseous fuels', 'other fossil fuels', 'peat', 'biomass']
FUEL_VOCAB = set(FUELS) | {'gasoline', 'diesel oil', 'liquefied petroleum gases (lpg)', 'liquefied petroleum gases',
                           'other liquid fuels', 'aviation gasoline', 'jet kerosene', 'residual fuel oil',
                           'gas/diesel oil', 'natural gas', 'other liquid fuels (please specify)'}
# plausible IEF ranges (t CO2/TJ), from IPCC 2006 Vol2 Ch1 Table 1.4: min lower / max upper of
# the fuels that belong to each CRT aggregate (see RESULT.md).
IEF_RANGE = {'liquid fuels': (48.2, 115.0), 'solid fuels': (37.3, 308.0), 'gaseous fuels': (54.3, 58.3),
             'other fossil fuels': (72.2, 183.0), 'peat': (100.0, 108.0)}
METHANE_BOUND = F(5486, 100)  # t CO2/TJ for pure methane, NCV basis: 44.0095 / 802.3 kJ/mol
METHANE_BOUND_GCV = F(4942, 100)  # GCV basis: 44.0095 / 890.6 kJ/mol
IPCC_NG_LO = F(543, 10)  # IPCC 2006 Vol 2 Table 1.4, natural gas, lower limit (t/TJ, NCV)


def gas_floor(basis):
    """Floor for the CO2 IEF of gaseous fuels. A natural gas below the pure-methane value needs
    non-carbon combustibles (hydrogen); we flag only values below the smaller of the methane bound
    and the IPCC lower limit (NCV), or below the GCV methane bound whenever GCV is declared."""
    if 'GCV' in (basis or '').upper():
        return METHANE_BOUND_GCV
    return min(METHANE_BOUND, IPCC_NG_LO)


def fuel_checks(fd, sh, G):
    for part in ['Table1.A(a)s1', 'Table1.A(a)s2', 'Table1.A(a)s3', 'Table1.A(a)s4']:
        if part not in sh:
            continue
        t = sh[part]
        hm = {}
        for c in range(3, 20):
            h = t.header(c, range(6, 10)).upper()
            hm[c] = h
        # identify columns: AD (TJ), NCV/GCV, IEF CO2, IEF CH4, IEF N2O, EM CO2, EM CH4, EM N2O
        cols = {}
        ad = [c for c, h in hm.items() if 'CONSUMPTION' in h or '(TJ)' in h]
        if not ad:
            continue
        cols['AD'] = ad[0]
        iefc = [c for c, h in hm.items() if 'IMPLIED' in h or '(T/TJ)' in h]
        emc = [c for c, h in hm.items() if 'EMISSIONS' in h and 'IMPLIED' not in h]
        # layout: AD, NCV, IEF CO2, IEF CH4, IEF N2O, EM CO2, EM CH4, EM N2O
        a = cols['AD']
        cols.update({'IEF_CO2': a + 2, 'IEF_CH4': a + 3, 'IEF_N2O': a + 4, 'CO2': a + 5, 'CH4': a + 6, 'N2O': a + 7,
                     'CAPT': a + 8})
        cur = None
        block = {}
        blocks = []
        for r in t.rows:
            if r < 10:
                continue
            lab = t.label(r).strip()
            low = re.sub(r'\s*\(\d+(,\d+)*\)\s*$', '', lab.lower()).strip()
            low = re.sub(r'\s*\(\d+\)', '', low).strip()
            if re.match(r'^\(\d+\)', lab) or low.startswith('note'):
                break
            cd = code_of(lab)
            if lab and cd is None:
                if cur is not None:
                    if low in FUEL_VOCAB and low not in block['fuels']:
                        block['fuels'][low] = r
                    else:
                        block['bad'] = True
            elif lab:
                cur = cd
                block = {'code': cur, 'row': r, 'fuels': {}, 'label': lab, 'bad': False}
                blocks.append(block)
        for b in blocks:
            if not b['fuels']:
                continue
            hr = b['row']
            if b['bad']:
                fd.nskipped = getattr(fd, 'nskipped', 0) + 1
            # aggregate = sum of fuels (AD incl. biomass; CO2 excl. biomass; CH4/N2O incl. biomass)
            for key, inc_bio in ([] if b['bad'] else [('AD', True), ('CO2', False), ('CH4', True), ('N2O', True)]):
                c = cols[key]
                tcell = t.get(hr, c)
                if tcell is None or not (tcell.num or tcell.is_key):
                    continue
                terms = []
                for fu, rr in b['fuels'].items():
                    if fu == 'biomass' and not inc_bio:
                        continue
                    x = t.get(rr, c)
                    if x is not None and (x.num or x.is_key):
                        terms.append((1, x, ref(part, rr, c)))
                if terms and (tcell.num or any(x.num for _, x, _ in terms)):
                    fd.identity('fuel-sum:Table1.A(a)', part, tcell, ref(part, hr, c), terms,
                                label='%s %s = sum of fuels' % (b['code'], key), gas=key if key != 'AD' else None,
                                gwp=G.get(key, 1) if key != 'AD' else 0)
            # IEF identity and plausibility per fuel
            for fu, rr in b['fuels'].items():
                adc = t.get(rr, cols['AD'])
                if adc is None or not adc.num or adc.v == 0:
                    continue
                for g, iefk, unit in [('CO2', 'IEF_CO2', 1000), ('CH4', 'IEF_CH4', 10 ** 6), ('N2O', 'IEF_N2O', 10 ** 6)]:
                    em, ief = t.get(rr, cols[g]), t.get(rr, cols[iefk])
                    if em is None or ief is None or not em.num or not ief.num:
                        continue
                    # emissions[kt] * unit = IEF * AD[TJ]; for CO2 the tool's IEF is gross of the
                    # amount captured (column 'Amount captured'), so add it back
                    capt = t.get(rr, cols['CAPT']) if g == 'CO2' else None
                    cv = abs(capt.v) if (capt is not None and capt.num) else 0  # captured is reported negative by some Parties
                    cr = capt.r if (capt is not None and capt.num) else 0
                    lhs = (em.v + cv) * unit
                    rhs = ief.v * adc.v
                    tol = (em.r + cr) * unit + ief.r * abs(adc.v) + adc.r * abs(ief.v) + 4 * U * (abs(lhs) + abs(rhs))
                    fd.nchecks += 1
                    if abs(lhs - rhs) > tol:
                        d_kt = (rhs - lhs) / unit
                        fd.out.append(dict(fd.ctx, check='ief-identity', sheet=part, cell=ref(part, rr, cols[iefk]),
                                           label='%s %s IEF x AD = emissions [%s]' % (b['code'], fu, g), gas=g,
                                           reported=ief.text, computed=str(lhs / adc.v), computed_float=float(lhs / adc.v),
                                           diff_float=float(d_kt), diff_co2e=float(d_kt * G.get(g, 1)), tol=float(tol / unit),
                                           terms=[[em.text, ref(part, rr, cols[g])], [adc.text, ref(part, rr, cols['AD'])]],
                                           note='IEF inconsistent with emissions/AD'))
                # plausibility of CO2 IEF computed from emissions / AD
                em = t.get(rr, cols['CO2'])
                capt = t.get(rr, cols['CAPT'])
                cv = abs(capt.v) if (capt is not None and capt.num) else 0
                if fu in IEF_RANGE and em is not None and em.num and em.v != 0:
                    ief = (em.v + cv) * 1000 / adc.v
                    lo, hi = IEF_RANGE[fu]
                    basis = t.get(rr, cols['AD'] + 1)
                    basis = basis.text if basis else ''
                    co2 = em.v
                    if ief < 0 or ief > 1000:
                        fd.flag('ief-impossible', part, ref(part, rr, cols['CO2']), '%s %s' % (b['code'], fu),
                                em.text, 'CO2 IEF %.3f t/TJ (AD %s TJ) is physically impossible' % (float(ief), adc.text),
                                co2e=None, gas='CO2', extra=dict(ief=float(ief), ad=adc.text, basis=basis))
                    elif fu == 'gaseous fuels' and ief < gas_floor(basis) and b['code'] in ('1.A',):
                        fd.flag('ief-below-methane', part, ref(part, rr, cols['CO2']), '%s %s' % (b['code'], fu),
                                em.text, 'gaseous-fuel CO2 IEF %.3f t/TJ below floor %.2f (%s basis)' % (float(ief), float(gas_floor(basis)), basis),
                                gas='CO2', extra=dict(ief=float(ief), ad=adc.text, basis=basis,
                                                      co2e_gap_to_bound=float((gas_floor(basis) * adc.v / 1000) - co2)))
                    elif (ief < lo or ief > hi) and b['code'] in ('1.A',) and 'GCV' not in basis.upper():
                        fd.flag('ief-outside-ipcc', part, ref(part, rr, cols['CO2']), '%s %s' % (b['code'], fu),
                                em.text, 'CO2 IEF %.3f t/TJ outside IPCC 2006 default range [%s, %s] for %s' % (float(ief), lo, hi, fu),
                                gas='CO2', extra=dict(ief=float(ief), ad=adc.text, basis=basis))


def ra_sa(fd, sh):
    t = sh.get('Table1.A(c)')
    if not t:
        return
    for r in t.rows:
        lab = t.label(r).strip().lower()
        if lab.startswith('total'):
            ra, sa, pct = t.get(r, 5), t.get(r, 7), t.get(r, 9)
            if ra and sa and ra.num and sa.num and sa.v != 0:
                diff = (ra.v - sa.v) / sa.v * 100
                fd.nchecks += 1
                if pct and pct.num:
                    tol = F(1, 10 ** 6) + abs(pct.v) * F(1, 10 ** 9)
                    if abs(pct.v - diff) > tol + pct.r:
                        fd.out.append(dict(fd.ctx, check='ra-sa-pct', sheet='Table1.A(c)', cell=ref('Table1.A(c)', r, 9),
                                           label='RA/SA % difference recomputed', reported=pct.text,
                                           computed_float=float(diff), diff_float=float(pct.v - diff), diff_co2e=None))
                if abs(diff) > 2:
                    fd.flag('ra-sa>2%', 'Table1.A(c)', ref('Table1.A(c)', r, 9), 'Total RA vs SA',
                            pct.text if pct else '', 'RA-SA CO2 difference %.3f%% (RA %s kt, SA %s kt)' % (float(diff), ra.text, sa.text),
                            co2e=float(ra.v - sa.v), gas='CO2',
                            extra=dict(pct=float(diff), ra=ra.text, sa=sa.text, gt5=abs(diff) > 5))
            break


SECTOR_NONNEG = ['Summary1', 'Summary2', 'Table1', 'Table2(I)', 'Table3', 'Table5']


def negatives(fd, sh):
    """Negative emissions are impossible outside LULUCF (sector 4) and removal-type rows."""
    for nm in SECTOR_NONNEG:
        t = sh.get(nm)
        if not t:
            continue
        hm = header_map(t)
        codes = t.code_rows()
        memo = codes.pop('__memo__', None)
        for cd, r in codes.items():
            if cd == 'T' or cd.startswith('4') or cd.startswith('1.D') or cd.startswith('5.F') or (memo and r > memo):
                continue
            for c, g in hm.items():
                x = t.get(r, c)
                if x and x.num and x.v < 0:
                    fd.flag('negative', nm, ref(nm, r, c), '%s [%s]' % (cd, g), x.text,
                            'negative value outside LULUCF', gas=g)


def main():
    import gzip
    party_filter = set(sys.argv[1:])
    outdir = os.path.join(cache.ROOT, 'work')
    allf, summ = [], []
    for p, s, y in cache.files():
        if party_filter and p not in party_filter:
            continue
        meta, raw = cache.load(p, s, y)
        if meta.get('role') in ('previous', 'btr'):
            continue
        g = {}
        fd = check_file(p, s, y, meta, raw, g)
        allf.extend(fd.out)
        summ.append(dict(party=p, sub=s, year=y, nchecks=fd.nchecks, nfind=len(fd.out), **g))
    tag = '_'.join(sorted(party_filter)) if party_filter else 'all'
    with open(os.path.join(outdir, 'findings_%s.jsonl' % tag), 'w') as f:
        for x in allf:
            f.write(json.dumps(x) + '\n')
    with open(os.path.join(outdir, 'filesummary_%s.json' % tag), 'w') as f:
        json.dump(summ, f, indent=0)
    from collections import Counter
    print('files', len(summ), 'checks', sum(x['nchecks'] for x in summ), 'findings', len(allf))
    print(Counter(x['check'] for x in allf).most_common(40))


if __name__ == '__main__':
    main()
