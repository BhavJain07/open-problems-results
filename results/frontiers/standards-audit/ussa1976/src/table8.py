"""Check Table 8 (printed p.9): H<->Z conversions and the two M/M0 columns.

Values transcribed by hand from the page image (crop data/crops/table8_p9.png).
"""
exec(open('./lean-frontiers/standards-audit/ussa1976/src/_paths.py').read())
import json
from atm76 import mp, F, Z_of_H, H_of_Z

LEFT = [  # H, Z, M/M0  (geopotential argument)
    (79000, '79994.1', '1.000000'), (79500, '80506.9', '0.999996'),
    (80000, '81019.6', '0.999988'), (80500, '81532.5', '0.999969'),
    (81000, '82045.4', '0.999938'), (81500, '82558.6', '0.999904'),
    (82000, '83071.5', '0.999864'), (82500, '83584.8', '0.999822'),
    (83000, '84098.0', '0.999778'), (83500, '84611.4', '0.999731'),
    (84000, '85124.8', '0.999681'), (84500, '85638.4', '0.999679')]
RIGHT = [  # Z, H, M/M0  (geometric argument)
    (80000, '79005.7', '1.000000'), (80500, '79493.3', '0.999996'),
    (81000, '79980.8', '0.999989'), (81500, '80468.2', '0.999971'),
    (82000, '80955.7', '0.999941'), (82500, '81443.0', '0.999909'),
    (83000, '81930.2', '0.999870'), (83500, '82417.3', '0.999829'),
    (84000, '82904.4', '0.999786'), (84500, '83391.4', '0.999741'),
    (85000, '83878.4', '0.999694'), (85500, '84365.2', '0.999641'),
    (86000, '84852.0', '0.999579')]


def lagrange(xs, ys, x):
    s = F(0)
    for i in range(len(xs)):
        t = F(ys[i])
        for j in range(len(xs)):
            if j != i:
                t *= (x - xs[j]) / F(xs[i] - xs[j])
        s += t
    return s


def interp_right(z):
    """Cubic Lagrange interpolation of the geometric-argument M/M0 column."""
    zs = [F(r[0]) for r in RIGHT]
    ms = [F(r[2]) for r in RIGHT]
    # choose 4 nearest nodes
    idx = sorted(range(len(zs)), key=lambda i: abs(zs[i] - z))[:4]
    idx.sort()
    return lagrange([zs[i] for i in idx], [ms[i] for i in idx], z)


out = {'left_Z': [], 'right_H': [], 'left_M': []}
for H, Zs, Ms in LEFT:
    z = Z_of_H(H)
    out['left_Z'].append(dict(H=H, printed=Zs, model=mp.nstr(z, 9),
                              err_dm=float((F(Zs) - z) * 10)))
    mi = interp_right(z)
    out['left_M'].append(dict(H=H, Z=mp.nstr(z, 8), printed=Ms, interp_from_right=mp.nstr(mi, 8),
                              diff_1e6=float((F(Ms) - mi) * 10 ** 6)))
for Z, Hs, Ms in RIGHT:
    h = H_of_Z(Z)
    out['right_H'].append(dict(Z=Z, printed=Hs, model=mp.nstr(h, 9), err_dm=float((F(Hs) - h) * 10)))

# first differences of the left M/M0 column
lm = [F(r[2]) for r in LEFT]
out['left_M_first_diff_1e6'] = [float((lm[i + 1] - lm[i]) * 10 ** 6) for i in range(len(lm) - 1)]
rm = [F(r[2]) for r in RIGHT]
out['right_M_first_diff_1e6'] = [float((rm[i + 1] - rm[i]) * 10 ** 6) for i in range(len(rm) - 1)]
print(json.dumps(out, indent=1))
