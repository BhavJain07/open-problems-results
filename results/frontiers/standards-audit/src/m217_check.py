"""Generic recomputation of MIL-HDBK-217F factor tables.
Table file format (transcribed by eye from page images):
  @source <text>
  @x <x values separated by spaces>
  <column name> | <formula in x, mpmath names allowed: exp, log, sqrt> | <printed values; '-' = blank>
Precision: each printed value is compared at max(2, its own significant figures).
Usage: python3 m217_check.py table.txt [more tables...]"""
import sys, mpmath, json
mpmath.mp.dps = 40
env = {n: getattr(mpmath, n) for n in ('exp', 'log', 'sqrt', 'log10', 'pi')}
env['mpf'] = mpmath.mpf
def ulp_of(s):
    """Half-width convention: decimals printed -> last decimal place; integers -> 2 s.f.;
    E-notation -> max(2, significant digits) s.f."""
    p = mpmath.mpf(s)
    S = s.upper()
    if 'E' in S:
        digits = ''.join(ch for ch in S.split('E')[0] if ch.isdigit()).lstrip('0').rstrip('0')
        sf = max(2, len(digits))
        return mpmath.mpf(10) ** (mpmath.floor(mpmath.log10(abs(p))) - sf + 1), p
    if '.' in s:
        return mpmath.mpf(10) ** -len(s.split('.')[1]), p
    n = len(s.lstrip('-'))
    return (mpmath.mpf(10) ** (n - 2) if n >= 2 else mpmath.mpf('0.1')), p
out = []
tot = 0
for fn in sys.argv[1:]:
    src, xs, fixed_ulp = fn, None, None
    for line in open(fn):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('#'): continue
        if line.startswith('@source'): src = line[8:].strip(); fixed_ulp = None; continue
        if line.startswith('@x'): xs = line[3:].split(); continue
        if line.startswith('@ulp'): fixed_ulp = mpmath.mpf(line[5:].strip()); continue
        name, formula, vals = [t.strip() for t in line.split('|')]
        vals = vals.split()
        assert len(vals) == len(xs), (fn, name, len(vals), len(xs))
        for x, v in zip(xs, vals):
            if v == '-': continue
            tot += 1
            val = eval(formula, dict(env, x=mpmath.mpf(x)))
            ulp, p = ulp_of(v)
            if fixed_ulp is not None: ulp = fixed_ulp
            e = (p - val) / ulp
            if abs(e) > 0.5:
                rec = dict(source=src, column=name, x=x, printed=v, formula=formula, value=mpmath.nstr(val, 8),
                           err_ulp=round(float(e), 3), rel=round(float((p - val) / val), 5),
                           cls='ROUND' if abs(e) <= 1 else 'BAD')
                out.append(rec)
                print(f"{rec['cls']:5s} {src[:40]:40s} {name:22s} x={x:>8s} printed={v:>9s} formula={rec['value']:>12s} ulp={rec['err_ulp']:+.2f}")
print(f'{tot} entries checked, {len(out)} flagged ({sum(r["cls"]=="BAD" for r in out)} beyond 1 ulp)')
