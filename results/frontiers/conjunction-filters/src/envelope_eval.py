"""Evaluate the provably sound SGP4-envelope apogee/perigee filter:
(1) it never rejects any of the 7-day sub-5 km SGP4 conjunctions (as the
    theorem guarantees); (2) pruning power over all near-Earth pairs compared
    with the classical (unsound) filter at various pads."""
import csv, sys, bisect
import numpy as np
D = 5.0
env = {}
with open('../results/envelope.csv') as f:
    for r in csv.DictReader(f):
        env[r['cat']] = r
viol = 0; n = 0; worst = -1e9
with open('../results/conj7_5km.csv') as f:
    for r in csv.DictReader(f):
        a, b = env.get(r['cat1']), env.get(r['cat2'])
        if a is None or b is None:
            continue
        n += 1
        g = max(float(a['rmin_km']), float(b['rmin_km'])) - min(float(a['rmax_km']), float(b['rmax_km']))
        worst = max(worst, g - D)
        if g > D:
            viol += 1
print('conjunctions checked', n, 'envelope-filter false negatives', viol, 'max (gap-D)', worst)

def rejected(lo, hi, thr):
    lo = np.sort(np.asarray(lo)); hi = np.asarray(hi)
    # pairs (i,j) with lo_j - hi_i > thr
    idx = np.searchsorted(lo, hi + thr, side='right')
    return int((len(lo) - idx).sum())
cats = list(env)
N = len(cats); tot = N * (N - 1) // 2
rmin = np.array([float(env[c]['rmin_km']) for c in cats]); rmax = np.array([float(env[c]['rmax_km']) for c in cats])
qK = np.array([float(env[c]['qK']) for c in cats]); QK = np.array([float(env[c]['QK']) for c in cats])
print('objects', N, 'pairs', tot)
print('sound envelope filter (pad 0): rejects %.4f of pairs' % (rejected(rmin, rmax, D) / tot))
for pad in (0, 5, 10, 20, 30, 50, 90):
    print('classical K filter pad %2d km: rejects %.4f of pairs' % (pad, rejected(qK, QK, D + pad) / tot))
w = rmax - rmin; wk = QK - qK
print('band width median: envelope %.2f km, K %.2f km' % (np.median(w), np.median(wk)))
lo_ex = qK - rmin; hi_ex = rmax - QK
print('envelope excess below qK: median %.2f, 99%% %.2f, max %.2f km' % (np.median(lo_ex), np.percentile(lo_ex, 99), lo_ex.max()))
print('envelope excess above QK: median %.2f, 99%% %.2f, max %.2f km' % (np.median(hi_ex), np.percentile(hi_ex, 99), hi_ex.max()))
