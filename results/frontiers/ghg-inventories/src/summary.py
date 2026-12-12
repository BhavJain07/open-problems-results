"""Aggregate classified findings into tables for RESULT.md / paper (work/summary.json, work/summary.md)."""
import json
import os
import statistics
from collections import Counter, defaultdict

ROOT = './lean-frontiers/ghg-inventories'
W = os.path.join(ROOT, 'work')
from classify import ANNEX1  # noqa

L = [json.loads(l) for l in open(os.path.join(W, 'findings_classified.jsonl'))]
FS = json.load(open(os.path.join(W, 'filesummary_all.json')))
man = json.load(open(os.path.join(W, 'manifest.json')))
REAL = ('substantive', 'unit-factor', 'decimal-shift', 'gwp-set', 'notation-key')
out = {}
md = []

# coverage
parties = sorted(set(s['party'] for s in FS))
a1 = [p for p in parties if p in ANNEX1]
yrs = defaultdict(list)
for s in FS:
    yrs[s['party']].append(s['year'])
latest = {p: max(v) for p, v in yrs.items()}
sub = {s['party']: s['sub'] for s in FS}
cross = sum(1 for _ in [0])
out['coverage'] = dict(parties=len(parties), annex1=len(a1), nonannex1=len(parties) - len(a1),
                       files=len(FS), checks_internal=sum(s['nchecks'] for s in FS),
                       party_years=len(FS), gwp=Counter(s.get('gwp') for s in FS))
md.append('## Coverage\n')
md.append('Parties %d (Annex I %d, non-Annex I %d); annual CRT files %d; internal checks %d.\n' % (
    len(parties), len(a1), len(parties) - len(a1), len(FS), out['coverage']['checks_internal']))
md.append('GWP set inferred from Summary1/Summary2 national rows: %s\n' % dict(out['coverage']['gwp']))

# class table
cc = Counter((x['cls'], 'A1' if x['annex1'] else 'NA1') for x in L)
classes = sorted(set(k[0] for k in cc))
md.append('\n## Findings by class\n\n| class | Annex I | non-Annex I |\n|---|---:|---:|')
for c in classes:
    md.append('| %s | %d | %d |' % (c, cc[(c, 'A1')], cc[(c, 'NA1')]))
out['classes'] = {c: [cc[(c, 'A1')], cc[(c, 'NA1')]] for c in classes}

# by check family x class
fam = Counter((x['check'].split(':')[0], x['cls']) for x in L)
out['family'] = {'%s|%s' % k: v for k, v in fam.items()}

# per party
pp = defaultdict(lambda: dict(n=0, maxco2e=0.0, sumco2e_latest=0.0, checks=Counter(), classes=Counter()))
for x in L:
    p = pp[x['party']]
    p['classes'][x['cls']] += 1
    if x['cls'] in REAL and not x['check'].startswith('table8'):
        p['n'] += 1
        v = abs(x.get('diff_co2e') or 0)
        p['maxco2e'] = max(p['maxco2e'], v)
        p['checks'][x['check']] += 1
md.append('\n## Per Party (latest submission audited)\n\n| Party | A1 | submission | years | inconsistencies (substantive+unit+decimal+GWP+notation) | max abs CO2e (kt) | main checks |\n|---|---|---|---|---:|---:|---|')
for p in parties:
    q = pp[p]
    md.append('| %s | %s | %s | %d-%d | %d | %.3g | %s |' % (
        p.replace('_', ' '), 'x' if p in ANNEX1 else '', sub[p], min(yrs[p]), max(yrs[p]), q['n'], q['maxco2e'],
        ', '.join('%s %d' % kv for kv in q['checks'].most_common(3))))
clean = [p for p in parties if pp[p]['n'] == 0]
clean_a1 = [p for p in clean if p in ANNEX1]
out['clean'] = clean
md.append('\nParties with no inconsistency of these classes: %d (Annex I: %d of %d).\n' % (len(clean), len(clean_a1), len(a1)))

# national-level per party latest year and all years
def is_nat(x):
    lab = x.get('label', '')
    return lab.startswith('T ') or lab.startswith('T = sum') or lab.startswith('Total with') or lab.startswith('Total without')

nat = defaultdict(float)
for x in L:
    # official national total = Summary2 'Total (net emissions)' (CO2e). National-level defect = how far
    # that total is from the sum of its sector rows, from the sum of its gas columns, and from the
    # with/without-LULUCF bottom lines, all in CO2e as printed (no GWP multiplication).
    if x['cls'] in REAL + ('unit-factor', 'decimal-shift') and is_nat(x) and (
            (x['check'] == 'sum:Summary2' and x.get('gas') == 'TOTAL') or x['check'] == 'gwp-row:Summary2' or x['check'] == 'totals'):
        k = (x['party'], x['year'])
        nat[k] = max(nat[k], abs(x.get('diff_co2e') or 0))
natl = {p: nat.get((p, latest[p]), 0.0) for p in parties}
out['national_latest'] = {p: v for p, v in natl.items() if v}
out['national_latest_sum'] = sum(natl.values())
out['national_allyears_sum'] = sum(nat.values())
out['national_partyyears'] = len(nat)
md.append('\n## National-total level\n\nParty-years in which the national total is not reproduced by its own identities: %d (Parties: %d).\n'
          % (len(nat), len(set(k[0] for k in nat))))
md.append('Sum over Parties of the largest national-level defect in each Party\'s latest year: %.1f kt CO2e; over all party-years: %.1f kt CO2e.\n'
          % (out['national_latest_sum'], out['national_allyears_sum']))
md.append('| Party | latest year | largest national-level defect (kt CO2e) |\n|---|---|---:|')
for p, v in sorted(natl.items(), key=lambda t: -t[1]):
    if v:
        md.append('| %s | %d | %.3f |' % (p.replace('_', ' '), latest[p], v))

# physical
ra = [x for x in L if x['check'] == 'ra-sa>2%']
ra_latest = [x for x in ra if x['year'] == latest[x['party']]]
md.append('\n## Physical plausibility\n')
md.append('Reference vs sectoral approach |difference| > 2%%: %d party-years (%d Parties); > 5%%: %d party-years (%d Parties). In latest year: >2%% %d Parties, >5%% %d Parties.\n' % (
    len(ra), len(set(x['party'] for x in ra)), sum(1 for x in ra if x.get('gt5')), len(set(x['party'] for x in ra if x.get('gt5'))),
    len(ra_latest), sum(1 for x in ra_latest if x.get('gt5'))))
md.append('| Party | year | RA-SA (%) | RA (kt) | SA (kt) |\n|---|---|---:|---:|---:|')
for x in sorted(ra_latest, key=lambda x: -abs(x['pct'])):
    md.append('| %s | %d | %.2f | %s | %s |' % (x['party'].replace('_', ' '), x['year'], x['pct'], x['ra'], x['sa']))
for k in ('ief-impossible', 'ief-below-methane', 'ief-outside-ipcc', 'negative'):
    xs = [x for x in L if x['check'] == k]
    md.append('\n%s: %d cells, Parties: %s' % (k, len(xs), dict(Counter(x['party'] for x in xs).most_common(12))))
out['ra'] = dict(n=len(ra), parties=len(set(x['party'] for x in ra)))

# recalculations
rc = json.load(open(os.path.join(W, 'recalc_all.json')))
tot = [r for r in rc if r['code'] == 'T']
byp = defaultdict(list)
for r in tot:
    byp[r['party']].append(r)
rec = []
for p, rs in byp.items():
    nz = [r for r in rs if abs(r['diff']) > 1e-6]
    mx = max(rs, key=lambda r: abs(r['diff']))
    rec.append((p, len(nz), len(rs), mx['year'], mx['diff'], mx['diff'] / mx['crt2025'] * 100 if mx['crt2025'] else 0))
md.append('\n## Recalculations CRT2025 -> CRT2026 (national total incl. LULUCF)\n\n| Party | years changed | years compared | year of largest change | change (kt CO2e) | % |\n|---|---:|---:|---|---:|---:|')
for r in sorted(rec, key=lambda r: -abs(r[5])):
    md.append('| %s | %d | %d | %d | %.1f | %.2f |' % (r[0].replace('_', ' '), r[1], r[2], r[3], r[4], r[5]))
t8 = [x for x in L if x['check'] == 'table8:previous']
md.append('\nTable 8 "previous submission" cells not equal to the CRT2025 file: %d, by Party %s\n' % (len(t8), dict(Counter(x['party'] for x in t8))))

# top findings
top = sorted([x for x in L if x['cls'] in REAL and not x['check'].startswith('table8')], key=lambda x: -abs(x.get('diff_co2e') or 0))
seen = set()
tops = []
for x in top:
    k = (x['party'], x['check'], x['label'].split(' ')[0])
    if k in seen:
        continue
    seen.add(k)
    tops.append(x)
    if len(tops) >= 40:
        break
md.append('\n## Largest inconsistencies (one per Party/check/category)\n\n| Party | sub | year | cell | identity | reported | implied | defect (kt CO2e) | class |\n|---|---|---|---|---|---:|---:|---:|---|')
for x in tops:
    md.append('| %s | %s | %d | %s | %s | %s | %s | %.4g | %s%s |' % (
        x['party'].replace('_', ' '), x['sub'], x['year'], x['cell'], x['label'][:70].replace('|', '/'),
        str(x['reported'])[:20], ('%.6g' % x['computed_float']) if x.get('computed_float') is not None else '',
        x.get('diff_co2e') or 0, x['cls'], (' (' + x['diagnosis']['kind'] + ' x' + x['diagnosis']['factor'] + ')') if x.get('diagnosis') else ''))
json.dump(tops, open(os.path.join(W, 'top_findings.json'), 'w'), indent=0)
json.dump(out, open(os.path.join(W, 'summary.json'), 'w'), indent=0, default=str)
open(os.path.join(W, 'summary.md'), 'w').write('\n'.join(md) + '\n')
print('\n'.join(md[:12]))
print('clean A1:', clean_a1)
