"""Generate Lean certificates for selected findings.

For each selected identity finding T = sum c_i x_i (reported strings), emit
  * `<name>_defect`: Th - sum c_i xh_i = d   (exact rational, by norm_num)
  * `<name>_certified`: no true values within the printed half-unit intervals satisfy the
    identity (via GHGInventories.certified_discrepancy), where the half-unit of a printed
    decimal with k fractional digits is 1/2 * 10^-k (a generous rounding budget).
Usage: gen_lean.py selected.json > Findings.lean
"""
import json
import math
import re
import sys
from fractions import Fraction as F


def dec(s):
    s = s.strip()
    if 'e' in s.lower():
        v = F(s)
        return '(%d / %d : ℚ)' % (v.numerator, v.denominator) if v.denominator != 1 else '(%d : ℚ)' % v.numerator
    return '(%s : ℚ)' % s


def half_unit(s):
    s = s.strip().lower()
    if 'e' in s:
        m, e = s.split('e')
        k = len(m.split('.')[1]) if '.' in m else 0
        k -= int(e)
    else:
        k = len(s.split('.')[1]) if '.' in s else 0
    return F(1, 2) / F(10) ** k if k >= 0 else F(1, 2) * F(10) ** (-k)


def frac(q):
    return '(%d / %d : ℚ)' % (q.numerator, q.denominator) if q.denominator != 1 else '(%d : ℚ)' % q.numerator


LOCALE = re.compile(r'^[+-]?(?:\d+|\d{1,3}(?:\.\d{3})+),\d+$')


def budget(s, v):
    """Half a unit in the last printed digit, but never less than half a unit in the 15th
    significant digit (stored doubles carry at most ~15-17 meaningful digits)."""
    h = half_unit(s)
    if v == 0:
        return h
    e = math.floor(math.log10(abs(float(v))))
    return max(h, F(1, 2) * F(10) ** (e - 14))


def val(s):
    s = s.strip()
    if any(k in s for k in ('NO', 'NE', 'NA', 'IE', 'C')) and not any(ch.isdigit() for ch in s):
        return '0', F(0), F(0)
    if LOCALE.match(s):  # decimal comma, dot thousands, stored as text
        s = s.replace('.', '').replace(',', '.')
    v = F(s)
    return dec(s), v, budget(s, v)


def emit(name, f):
    T = f['reported']
    Tl, Tv, Tr = val(T)
    terms = []
    for t in f['terms']:
        c, x = F(t[0]), t[1]
        xl, xv, xr = val(x)
        terms.append((c, xl, xv, xr, t[2]))
    n = len(terms)
    d = Tv - sum(c * xv for c, _, xv, _, _ in terms)
    budget = Tr + sum(abs(c) * xr for c, _, _, xr, _ in terms)
    assert abs(d) > budget, (name, float(d), float(budget))
    doc = '/-- %s %s %d, `%s`: %s.\nReported %s; ' % (f['party'].replace('_', ' '), f['sub'], f['year'], f['cell'],
                                                       f['label'].replace('`', "'"), T)
    doc += 'terms: ' + ', '.join('%s x `%s` (%s)' % (c, x, r) for c, x, _, _, r in [(t[0], t[1], 0, 0, t[2]) for t in f['terms']])
    doc += '.\nDefect %s; rounding budget %s. -/' % (float(d), float(budget))
    cs = ', '.join(frac(c) for c, *_ in terms)
    xs = ', '.join(xl for _, xl, *_ in terms)
    rs = ', '.join(frac(xr) for *_, xr, _ in terms)
    sumexpr = ' + '.join('%s * %s' % (frac(c), xl) for c, xl, *_ in terms)
    out = []
    out.append(doc)
    out.append('theorem %s_defect :\n    %s - (%s) = %s := by norm_num' % (name, Tl, sumexpr, frac(d)))
    out.append('')
    out.append('/-- No values within the printed rounding intervals satisfy the identity. -/')
    out.append('theorem %s_certified :\n    ¬ ∃ (T : ℚ) (x : Fin %d → ℚ), |%s - T| ≤ %s ∧\n'
               '      (∀ i ∈ (Finset.univ : Finset (Fin %d)), |(![%s] : Fin %d → ℚ) i - x i| ≤ (![%s] : Fin %d → ℚ) i) ∧\n'
               '      T = ∑ i ∈ (Finset.univ : Finset (Fin %d)), (![%s] : Fin %d → ℚ) i * x i := by\n'
               '  apply certified_discrepancy\n'
               '  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]\n'
               ''
               '  norm_num [abs_of_nonneg, abs_of_nonpos]'
               % (name, n, Tl, frac(Tr), n, xs, n, rs, n, n, cs, n))
    out.append('')
    return '\n'.join(out)


def main():
    sel = json.load(open(sys.argv[1]))
    print('import Formal.GHGInventories.Basic\n')
    print('/-!\n# Certified reporting inconsistencies in UNFCCC common reporting tables\n')
    print('Each value is the decimal string stored in the published CRT workbook (UNFCCC submission files,')
    print('via the PRIMAP mirror; MD5 keys in the audit manifest). `_defect` states the exact rational')
    print('defect of the identity; `_certified` states that no true values within the printed rounding')
    print('intervals satisfy it, so the inconsistency is not a rounding artefact. The interval radius is')
    print('half a unit in the last printed digit, and never less than half a unit in the 15th significant')
    print('digit. Notation keys (NO, NE, NA, IE) are read as 0. Text numbers with a decimal comma')
    print('(for example `2.542,25`) are read as 2542.25 with radius 0.005.\n-/\n')
    print('namespace GHGInventories.Findings\n\nopen GHGInventories\n')
    for i, f in enumerate(sel):
        print(emit('f%02d_%s' % (i + 1, f['party'][:3].lower().replace("'", '').replace('(', '')), f))
    print('end GHGInventories.Findings')


if __name__ == '__main__':
    main()
