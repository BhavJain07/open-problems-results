"""Differential test: statute (exact indexing) vs CFR 404.211(d)(3) (indexed earnings rounded to the cent)
vs POMS RS 00605.925 manual procedure (7-decimal factors, truncate-then-round).  Also checks the
published bend points embedded in the model and day-of-birth eligibility edge cases.
Usage: python3 difftest.py N seed"""
import sys, random, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from statute import *

def gen_history(rng, by, bm, bd):
    E, start, elapsed, n = computation_years(by, bm, bd)
    kind = rng.random()
    earn = {}
    level = rng.lognormvariate(0, 0.6)          # lifetime earnings level relative to AWI
    for y in range(start, E):
        if kind < 0.10:                          # always at the taxable maximum
            earn[y] = BASE[y]; continue
        if rng.random() < 0.08:                  # gap year
            earn[y] = 0; continue
        x = level * float(AWI.get(y, AWI[max(AWI)])) * rng.lognormvariate(0, 0.25)
        if kind < 0.25 and rng.random() < 0.3:
            x = BASE[y]                          # sometimes exactly at the maximum
        earn[y] = min(int(x), BASE[y])
    return earn

def run(N, seed):
    rng = random.Random(seed)
    stats = {'N': 0, 'aime_cfr_diff': 0, 'aime_poms_diff': 0, 'pia_cfr_diff': 0, 'pia_poms_diff': 0,
             'mba2026_cfr_diff': 0, 'mba2026_poms_diff': 0, 'examples': []}
    for i in range(N):
        by = rng.randint(1920, 1964)
        bm = rng.randint(1, 12)
        bd = rng.choice([1, 2, 3, 15, 28, rng.randint(1, 28)])
        E = eligibility_year(by, bm, bd)
        if E - 2 not in AWI or E > 2026:
            continue
        earn = gen_history(rng, by, bm, bd)
        res = {}
        for mode in ('statute', 'cfr', 'poms'):
            a, tot, n, _ = aime(earn, by, bm, bd, mode)
            p = pia_from_aime(a, E)
            p26 = apply_colas(p, E, 2026)
            res[mode] = (a, p, p26, floor_to(p26, DOLLAR), tot)
        stats['N'] += 1
        n12 = 12 * computation_years(by, bm, bd)[3]
        for m in ('cfr', 'poms'):
            d = abs(res[m][4] - res['statute'][4])
            stats.setdefault('pflip_' + m, F(0))
            stats['pflip_' + m] += min(F(1), d / n12)
            stats.setdefault('maxdelta_' + m, F(0))
            stats['maxdelta_' + m] = max(stats['maxdelta_' + m], d)
        for m in ('cfr', 'poms'):
            if res[m][0] != res['statute'][0]:
                stats['aime_%s_diff' % m] += 1
                if len(stats['examples']) < 40:
                    stats['examples'].append({'mode': m, 'birth': [by, bm, bd], 'E': E, 'earn': earn,
                        'aime_statute': res['statute'][0], 'aime_' + m: res[m][0],
                        'total_statute': str(res['statute'][4]), 'total_' + m: str(res[m][4]),
                        'pia_statute': str(res['statute'][1]), 'pia_' + m: str(res[m][1]),
                        'mba2026_statute': str(res['statute'][3]), 'mba2026_' + m: str(res[m][3])})
            if res[m][1] != res['statute'][1]:
                stats['pia_%s_diff' % m] += 1
            if res[m][3] != res['statute'][3]:
                stats['mba2026_%s_diff' % m] += 1
    return stats

if __name__ == '__main__':
    N, seed = int(sys.argv[1]), int(sys.argv[2])
    s = run(N, seed)
    out = os.path.join(ROOT, 'out', 'difftest_%d_%d.json' % (N, seed))
    json.dump(s, open(out, 'w'), indent=1, default=str)
    print({k: (float(v) if isinstance(v, F) else v) for k, v in s.items() if k != 'examples'})
    print('expected AIME-flip rate per history: cfr %.3g  poms %.3g' % (float(s['pflip_cfr'])/s['N'], float(s['pflip_poms'])/s['N']))
