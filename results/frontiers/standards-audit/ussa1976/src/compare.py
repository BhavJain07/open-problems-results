"""Compare parsed OCR rows of Tables I-III against the eq-based model.

Usage: python3 -I compare.py <parsed.csv> <out_cells.csv>
Writes one line per (row, column) cell with printed value, model value and
error in units of the last printed digit (ulp).
"""
import csv
import sys
from collections import Counter

sys.path.insert(0, './lean-frontiers/standards-audit/ussa1976/src')
from atm76 import props, mp, F  # noqa: E402

FIX = {'T': 3, 't': 3, 'TM': 3, 'g': 4, 'Hp': 1, 'V': 2, 'M': 3, 'Cs': 2}
MAN = ['P_mb', 'P_torr', 'P_ratio', 'rho', 'rho_ratio', 'n', 'nu', 'L',
       'mu', 'mu_ratio', 'eta', 'eta_ratio', 'kt', 'kt_ratio']


def toint(s):
    try:
        return int(s)
    except (TypeError, ValueError):
        return None


def repair_altitudes(rows):
    """Repair OCR errors in the primary altitude column using the regular grid."""
    by_page = {}
    for r in rows:
        by_page.setdefault(r['page'], []).append(r)
    for pg, rs in by_page.items():
        rs.sort(key=lambda r: int(r['y']))
        a = [toint(r['alt1']) for r in rs]
        # sign repair: minus signs are often lost; true altitudes increase down
        # the page, so a positive run whose magnitudes decrease is negative.
        for i in range(len(a)):
            if a[i] is None or a[i] <= 0:
                continue
            later = [abs(x) for x in a[i + 1:i + 6] if x is not None]
            earlier = [abs(x) for x in a[max(0, i - 5):i] if x is not None]
            votes = sum(1 for x in later if x < a[i]) + sum(1 for x in earlier if x > a[i])
            against = sum(1 for x in later if x > a[i]) + sum(1 for x in earlier if x < a[i])
            if votes > against:
                a[i] = -a[i]
        diffs = Counter(a[i + 1] - a[i] for i in range(len(a) - 1)
                        if a[i] is not None and a[i + 1] is not None)
        step = diffs.most_common(1)[0][0] if diffs else None
        for i, r in enumerate(rs):
            r['alt1_fixed'] = ''
            if step is None:
                continue
            prev = a[i - 1] if i > 0 else None
            nxt = a[i + 1] if i + 1 < len(a) else None
            if prev is not None and nxt is not None and nxt - prev == 2 * step and a[i] != prev + step:
                r['alt1_fixed'] = str(prev + step)
                a[i] = prev + step
            elif prev is None and nxt is not None and a[i] is not None and a[i] != nxt - step \
                    and i + 2 < len(a) and a[i + 2] == nxt + step:
                r['alt1_fixed'] = str(nxt - step)
                a[i] = nxt - step
            elif nxt is None and prev is not None and a[i] != prev + step and i >= 2 \
                    and a[i - 2] == prev - step:
                r['alt1_fixed'] = str(prev + step)
                a[i] = prev + step
            r['alt1_use'] = '' if a[i] is None else str(a[i])
    return rows


def main(inp, outp):
    rows = list(csv.DictReader(open(inp)))
    rows = repair_altitudes(rows)
    out = []
    last_exp = {}
    rows.sort(key=lambda r: (int(r['page']), int(r['y'])))
    curpage = None
    for r in rows:
        if r['page'] != curpage:
            curpage = r['page']
            last_exp = {}
        a1 = toint(r.get('alt1_use'))
        if a1 is None:
            continue
        geom = r['kind'] == 'geom'
        if geom and a1 > 86000:
            continue
        if not geom and a1 > 84852:
            continue
        p = props(Z=a1) if geom else props(H=a1)
        base = dict(page=r['page'], table=r['table'], kind=r['kind'], alt=a1, y=r['y'])
        # secondary altitude
        a2 = toint((r.get('alt2') or '').lstrip('-'))
        if a2 is not None:
            if a1 < 0:
                a2 = -a2
            true2 = p['H'] if geom else p['Z']
            err = F(a2) - true2
            out.append(dict(base, col='alt2', printed=a2, model=mp.nstr(true2, 10),
                            err_ulp=mp.nstr(err, 4), exp_printed='', exp_model='',
                            raw=r.get('alt2_raw', ''), box=r.get('alt2_box', '')))
        for c, dec in FIX.items():
            if c not in r or r[c] == '':
                continue
            v = F(r[c])
            m = p[c]
            err = (v - m) * mp.power(10, dec)
            out.append(dict(base, col=c, printed=r[c], model=mp.nstr(m, 12),
                            err_ulp=mp.nstr(err, 4), exp_printed='', exp_model='',
                            raw=r.get(c + '_raw', ''), box=r.get(c + '_box', '')))
        for c in MAN:
            if c not in r:
                continue
            e = r.get(c + '_e', '')
            if e != '':
                last_exp[c] = int(e)
            if r[c] == '':
                continue
            m = p['kt_fit'] if c == 'kt' else p[c]
            em = int(mp.floor(mp.log10(abs(m))))
            ep = last_exp.get(c)
            # mantissa comparison: normalize model to the printed exponent if it is
            # within one decade (rounding across 9.9999->1.0000); otherwise to its own.
            eu = em
            if ep is not None and ep - em in (-1, 1):
                eu = ep if abs(F(r[c]) - m / mp.power(10, ep)) < abs(F(r[c]) - m / mp.power(10, em)) else em
            mm = m / mp.power(10, eu)
            ndec = len(r[c].split('.')[1]) if '.' in r[c] else 4
            err = (F(r[c]) - mm) * 10 ** ndec
            out.append(dict(base, col=c, printed=r[c], model=mp.nstr(mm, 12),
                            err_ulp=mp.nstr(err, 4),
                            exp_printed='' if e == '' else e, exp_model=em,
                            raw=r.get(c + '_raw', ''), box=r.get(c + '_box', '')))
    with open(outp, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    # summary
    tot = Counter()
    bad = Counter()
    for o in out:
        tot[(o['table'], o['col'])] += 1
        if abs(float(o['err_ulp'])) > 1.0:
            bad[(o['table'], o['col'])] += 1
    for k in sorted(tot):
        print(k, tot[k], 'gt1ulp', bad[k])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
