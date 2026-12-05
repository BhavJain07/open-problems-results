#!/usr/bin/env python3
"""Re-verify a sample of the records used by the n=49 certificates, FROM SCRATCH:
regenerate F_m with gen49.py (and compare with cnf_sha256.txt), rebuild the formula of the record
(F_m + cube units [+ negated children for coverage records]), solve with CaDiCaL writing an LRAT
proof TO DISK, check it with lrat-check (not streamed), and optionally (--second) also with
kissat + drat-trim.  Input: the JSONL from  scripts/stats49.py --list-used.
usage (from open-problems/erdos-85):
  tools/venv/bin/python scripts/recheck49.py used.jsonl OUTDIR [--sample 300] [--top 20] [--all-coverage]
                                     [--seed S] [--second] [--dry-run] [--cadical PATH] [--lratcheck PATH]
Writes OUTDIR/recheck.tsv: m kind ncube nchildren orig_secs cadical_exit lrat_verdict [kissat_exit drat_verdict] secs"""
import sys, os, json, random, subprocess, hashlib, time, argparse
ap = argparse.ArgumentParser()
ap.add_argument('used'); ap.add_argument('out')
ap.add_argument('--sample', type=int, default=300, help='random VERIFIED/CNCLEAF records')
ap.add_argument('--top', type=int, default=20, help='plus the K records with the largest logged time')
ap.add_argument('--all-coverage', action='store_true', help='plus EVERY SPLIT and CNCCOVER record')
ap.add_argument('--seed', type=int, default=20261204)
ap.add_argument('--second', action='store_true')
ap.add_argument('--dry-run', action='store_true')
ap.add_argument('--cadical', default='tools/cadical/build/cadical')
ap.add_argument('--lratcheck', default='tools/drat-trim/lrat-check')
ap.add_argument('--kissat', default='tools/kissat/build/kissat')
ap.add_argument('--drattrim', default='tools/drat-trim/drat-trim')
a = ap.parse_args()
L = [json.loads(l) for l in open(a.used)]
rnd = random.Random(a.seed)
leafs = [d for d in L if d['kind'] in ('VERIFIED', 'CNCLEAF')]
pick = rnd.sample(leafs, min(a.sample, len(leafs)))
pick += sorted(leafs, key=lambda d: -(d['secs'] or 0))[:a.top]
if a.all_coverage: pick += [d for d in L if d['kind'] in ('SPLIT', 'CNCCOVER')]
seen = set(); sel = []
for d in pick:
    k = (d['m'], d['kind'], tuple(sorted(d['cube'])))
    if k not in seen: seen.add(k); sel.append(d)
print('%d records selected (%s)' % (len(sel), {k: sum(1 for d in sel if d['kind'] == k) for k in ('VERIFIED', 'CNCLEAF', 'SPLIT', 'CNCCOVER')}))
if a.dry_run:
    for d in sel[:10]: print(d['m'], d['kind'], len(d['cube']), 'literals,', len(d['children']), 'children, logged', d['secs'], 's')
    sys.exit(0)
os.makedirs(a.out, exist_ok=True)
base = {}
def F(m):
    if m not in base:
        f = os.path.join(a.out, 'F_%s.cnf' % m)
        subprocess.run(['tools/venv/bin/python', 'scripts/gen49.py', '--mvec', m, '--sym', '-o', f], check=True, stderr=subprocess.DEVNULL)
        h = hashlib.sha256(open(f, 'rb').read()).hexdigest()
        rec = open('results/cert49/%s/cnf_sha256.txt' % m).read().strip()
        if h != rec: sys.exit('HASH MISMATCH for %s: %s vs %s' % (m, h, rec))
        lines = open(f).read().split('\n')
        hdr = [l for l in lines if l.startswith('p cnf')][0].split()
        body = '\n'.join(l for l in lines if l and l[0] not in 'cp') + '\n'
        base[m] = (int(hdr[2]), int(hdr[3]), body)
    return base[m]
tsv = open(os.path.join(a.out, 'recheck.tsv'), 'a')
for i, d in enumerate(sel):
    nv, nc, body = F(d['m'])
    extra = [[-x for x in c] for c in d['children']] if d['kind'] in ('SPLIT', 'CNCCOVER') else []
    f = os.path.join(a.out, 'f.cnf'); p = os.path.join(a.out, 'p.proof')
    with open(f, 'w') as h:
        h.write('p cnf %d %d\n' % (nv, nc + len(d['cube']) + len(extra))); h.write(body)
        for u in d['cube']: h.write('%d 0\n' % u)
        for c in extra: h.write(' '.join(map(str, c)) + ' 0\n')
    t0 = time.time()
    r = subprocess.run([a.cadical, '-q', '--lrat=true', '--binary=false', f, p], stdout=subprocess.DEVNULL).returncode
    v = 'n/a'
    if r == 20:
        o = subprocess.run([a.lratcheck, f, p], stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.decode(errors='ignore')
        v = 'VERIFIED' if 'c VERIFIED' in o.replace('\r', '').split('\n') else 'NOTVERIFIED'
    os.remove(p) if os.path.exists(p) else None
    row = [d['m'], d['kind'], str(len(d['cube'])), str(len(d['children'])), str(d['secs']), str(r), v]
    if a.second:
        r2 = subprocess.run([a.kissat, '-q', f, p], stdout=subprocess.DEVNULL).returncode
        v2 = 'n/a'
        if r2 == 20:
            o = subprocess.run([a.drattrim, f, p, '-t', '100000'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.decode(errors='ignore')
            v2 = 'VERIFIED' if 's VERIFIED' in o.replace('\r', '').split('\n') else 'NOTVERIFIED'
        os.remove(p) if os.path.exists(p) else None
        row += [str(r2), v2]
    row.append('%.0f' % (time.time() - t0))
    tsv.write('\t'.join(row) + '\n'); tsv.flush()
    print(i + 1, '/', len(sel), '\t'.join(row), flush=True)
os.remove(f)
for m in base: os.remove(os.path.join(a.out, 'F_%s.cnf' % m))
