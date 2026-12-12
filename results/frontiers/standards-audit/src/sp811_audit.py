"""Audit NIST SP 811 (2008) Appendix B.8/B.9 conversion factors.
Usage: python3 -I sp811_audit.py entries.json results.json"""
import sys, re, json
from fractions import Fraction as F
import mpmath
sys.path.insert(0, __import__('os').path.dirname(__file__))
from sp811_model import evaluate
from units import Q

E = json.load(open(sys.argv[1]))
res = []
for e in E:
    ps = [p for p in e['parts'] if re.search(r'\w', p)]
    ps = [re.sub(r'\s*\.$', '', p) for p in ps]
    r = dict(section=e['section'], page=e['page'], mant=e['mant'], exp=e['exp'], bold=e['bold'], text=e['text'])
    if any(x in e['text'] for x in ('= t', '=  (t', '= (T', 'divide 235', '≈')) and len(ps) != 2:
        # formula rows glued to the following entry: keep the last two parts and drop formula prefix
        ps = ps[-2:]
        ps[0] = re.sub(r'^.*?(?:273\.15|1\.8|deg\. cent\.|per gallon)\s+', '', ps[0])
    if len(ps) < 2:
        r['status'] = 'unparsed'; res.append(r); continue
    r['from'], r['to'] = ps[-2], ps[-1]
    try:
        qf, how_f, nf = evaluate(ps[-2])
        qt, how_t, nt = evaluate(ps[-1])
    except Exception as ex:
        r['status'] = 'no-model'; r['err'] = repr(ex); res.append(r); continue
    if nf == 'mil' and qt.dim[7] == 1:   # B.9 ANGLE section: angular mil
        from sp811_model import MANUAL
        qf, nf = MANUAL['mil (angle)'], 'mil (angle)'
    r['from_name'], r['to_name'], r['how'] = nf, nt, how_f
    if qf is None or qt is None:
        r['status'] = 'non-derivable'; res.append(r); continue
    r['dim_from'], r['dim_to'] = qf.dimstr(), qt.dimstr()
    if qf.dim != qt.dim:
        r['status'] = 'DIM-MISMATCH'; res.append(r); continue
    ratio = qf / qt
    val = ratio.mp()
    printed = F(e['mant']) * F(10) ** e['exp']
    ndec = len(e['mant'].split('.')[1]) if '.' in e['mant'] else 0
    ulp = F(1, 10 ** ndec) * F(10) ** e['exp']
    exact = ratio.k == 0
    r['exact_value'] = str(ratio.c) if exact else None
    r['value'] = mpmath.nstr(val, 20)
    diff = (mpmath.mpf(printed.numerator) / printed.denominator - val)
    r['err_ulp'] = float(diff / (mpmath.mpf(ulp.numerator) / ulp.denominator))
    r['rel_err'] = float(diff / val)
    if e['bold']:
        if exact and ratio.c == printed:
            r['status'] = 'ok-exact'
        else:
            r['status'] = 'BOLD-NOT-EXACT'
    else:
        if abs(r['err_ulp']) <= 0.5:
            r['status'] = 'ok-rounded'
            if exact and ratio.c == printed:
                r['status'] = 'ok-exact-but-not-bold'
        elif abs(r['err_ulp']) <= 1.0:
            r['status'] = 'ROUNDING-1ULP'
        else:
            r['status'] = 'WRONG'
    res.append(r)
json.dump(res, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
import collections
print(collections.Counter(r['status'] for r in res))
