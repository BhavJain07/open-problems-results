#!/usr/bin/env python3
"""AUDIT (step 7/8 of AUDIT49_PLAN.md): re-solve selected n=49 records FROM SCRATCH and check every
proof with the formally verified checker cake_lpr.

For each record: regenerate F_m with gen49.py (must reproduce results/cert49/<m>/cnf_sha256.txt),
build F_m + cube units (+ negated children for coverage records) exactly as adapt2.py / run_cube.sh /
complement_check.sh did, run CaDiCaL with a binary LRAT proof written into a FIFO that cake_lpr
reads concurrently.  A record PASSES only if CaDiCaL exits 20 AND cake_lpr prints 's VERIFIED UNSAT'.
(cake_lpr only prints this if the empty clause is derived from the given CNF; a proof that stops
early, or is for another formula, is rejected.)  On a cake_lpr failure that looks like heap
exhaustion the record is retried once with a larger heap.

usage:
  recheck49_cake.py select used.jsonl SEL.jsonl --seed S [--sample 300] [--per-case 2] [--top 20]
  recheck49_cake.py run SEL.jsonl OUT.tsv [--workers 8] [--heap 1200] [--gen indep --tl SECONDS]
  recheck49_cake.py s3 OUT.tsv [--workers 8]        (step 8: the 26 cubes of the s>=3 case + coverage)
"""
import sys, os, json, random, subprocess, hashlib, time, argparse, threading, shutil, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CAD = 'tools/cadical/build/cadical'
CAKE = os.path.abspath(os.path.join(ROOT, '..', 'erdos-580', 'tools', 'cake_lpr', 'cake_lpr'))
PY = 'tools/venv/bin/python'
TMP = '/tmp/a49rc'


def select(a):
    L = [json.loads(l) for l in open(a.used)]
    rnd = random.Random(a.seed)
    leaves = [d for d in L if d['kind'] in ('VERIFIED', 'CNCLEAF')]
    bym = {}
    for d in leaves: bym.setdefault(d['m'], []).append(d)
    sel = []
    def add(d, why):
        d = dict(d); d['why'] = why; sel.append(d)
    # (A) every case certified by a single direct record: its root (empty cube)
    direct = [m for m, ds in bym.items() if len(ds) == 1 and ds[0]['cube'] == [] and
              not any(e['m'] == m and e['kind'] in ('SPLIT', 'CNCCOVER') for e in L)]
    for m in sorted(direct): add(bym[m][0], 'direct-root')
    # (B) every coverage record (cheap)
    for d in L:
        if d['kind'] in ('SPLIT', 'CNCCOVER'): add(d, 'coverage')
    # (C) stratified: per-case leaves for every non-direct case
    for m in sorted(bym):
        if m in direct: continue
        for d in rnd.sample(bym[m], min(a.per_case, len(bym[m]))): add(d, 'stratified')
    # (D) uniform random leaves (not direct roots)
    pool = [d for d in leaves if d['m'] not in direct]
    for d in rnd.sample(pool, a.sample): add(d, 'uniform')
    # (E) slowest leaves by logged time
    for d in sorted(pool, key=lambda d: -(d['secs'] or 0))[:a.top]: add(d, 'slowest')
    seen, out = set(), []
    for d in sel:
        k = (d['m'], d['kind'], tuple(sorted(d['cube'])))
        if k in seen: continue
        seen.add(k); out.append(d)
    with open(a.out, 'w') as f:
        for d in out: f.write(json.dumps(d) + '\n')
    from collections import Counter
    print('seed', a.seed, 'selected', len(out), Counter(d['why'] for d in out), Counter(d['kind'] for d in out),
          'cases covered', len({d['m'] for d in out}))


lock = threading.Lock()


GEN = 'gen49'
TL = 0
def gen(m, path):
    if GEN == 'indep':   # step 10: the independent encoder; no recorded hash to compare with
        subprocess.run([PY, 'scripts/indep49.py', m, '-o', path], check=True, stderr=subprocess.DEVNULL)
        return hashlib.sha256(open(path, 'rb').read()).hexdigest(), True
    subprocess.run([PY, 'scripts/gen49.py', '--mvec', m, '--sym', '-o', path], check=True, stderr=subprocess.DEVNULL)
    h = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    rec = open('results/cert49/%s/cnf_sha256.txt' % m).read().strip()
    return h, h == rec


def read_base(path):
    nv = nc = None; body = []
    with open(path) as f:
        for l in f:
            if l.startswith('p cnf'): _, _, nv, nc = l.split(); nv, nc = int(nv), int(nc)
            elif l.startswith('c') or not l.strip(): continue
            else: body.append(l)
    return nv, nc, ''.join(body)


def solve_check(nv, nc, body, cube, extra, heap, tag):
    T = tempfile.mkdtemp(prefix='j.', dir=TMP)
    try:
        f = T + '/f.cnf'; p = T + '/p.lrat'
        with open(f, 'w') as h:
            h.write('p cnf %d %d\n' % (nv, nc + len(cube) + len(extra))); h.write(body)
            for u in cube: h.write('%d 0\n' % u)
            for c in extra: h.write(' '.join(map(str, c)) + ' 0\n')
        fsha = hashlib.sha256(open(f, 'rb').read()).hexdigest()
        os.mkfifo(p)
        t0 = time.time()
        chk = subprocess.Popen(['nice', '-n', '5', CAKE, '--CML_HEAP_SIZE=%d' % heap, '--CML_STACK_SIZE=1024', f, p],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        r = subprocess.run(['nice', '-n', '5', CAD, '-q'] + (['-t', str(TL)] if TL else []) + ['--lrat=true', '--binary=true', f, p],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        t1 = time.time()
        if r != 20:
            # make sure the checker is not blocked on an unopened FIFO
            try:
                fd = os.open(p, os.O_WRONLY | os.O_NONBLOCK); os.close(fd)
            except OSError: pass
        try: out, err = chk.communicate(timeout=7200)
        except subprocess.TimeoutExpired: chk.kill(); out, err = b'', b'timeout'
        t2 = time.time()
        o = out.decode(errors='ignore').replace('\r', '')
        e = err.decode(errors='ignore').replace('\r', '').strip().split('\n')[-1][:80]
        v = 'VERIFIED' if 's VERIFIED UNSAT' in o.split('\n') else 'FAIL'
        return r, v, e, t1 - t0, t2 - t0, fsha
    finally:
        shutil.rmtree(T, ignore_errors=True)


def run(a):
    global GEN, TL
    GEN, TL = a.gen, a.tl
    sel = [json.loads(l) for l in open(a.sel)]
    os.makedirs(TMP, exist_ok=True)
    done = set()
    if os.path.exists(a.out):
        for l in open(a.out):
            t = l.rstrip('\n').split('\t')
            if len(t) > 2 and t[0].isdigit(): done.add(int(t[0]))
    # group into tasks: per m, chunks of estimated time <= 1200 s (one gen49 run per task)
    est = lambda d: (d['secs'] or 1) + 3
    bym = {}
    for i, d in enumerate(sel):
        if i not in done: bym.setdefault(d['m'], []).append((i, d))
    tasks = []
    for m, items in bym.items():
        items.sort(key=lambda t: -est(t[1]))
        cur, s = [], 0
        for it in items:
            if cur and s + est(it[1]) > 1200: tasks.append((m, cur, s)); cur, s = [], 0
            cur.append(it); s += est(it[1])
        if cur: tasks.append((m, cur, s))
    tasks.sort(key=lambda t: -t[2])
    print('%d records to do in %d tasks, est %.1f CPU-h' % (sum(len(t[1]) for t in tasks), len(tasks),
          sum(t[2] for t in tasks) / 3600), flush=True)
    out = open(a.out, 'a')
    cnt = [0]

    def task(t):
        m, items, _ = t
        fd, F = tempfile.mkstemp(prefix='F_%s.' % m, suffix='.cnf', dir=TMP); os.close(fd)
        try:
            h, ok = gen(m, F)
            nv, nc, body = read_base(F)
        finally:
            os.remove(F)
        for i, d in items:
            extra = [[-x for x in c] for c in d['children']] if d['kind'] in ('SPLIT', 'CNCCOVER') else []
            if not ok:
                row = [i, m, d['kind'], d['why'], len(d['cube']), len(d['children']), d['secs'], 'HASHMISMATCH', '', '', '', '', h]
            else:
                heap = a.heap
                r, v, e, ts, tt, fsha = solve_check(nv, nc, body, d['cube'], extra, heap, i)
                if r == 20 and v != 'VERIFIED':
                    heap = 6000
                    r, v, e, ts, tt, fsha = solve_check(nv, nc, body, d['cube'], extra, heap, i)
                row = [i, m, d['kind'], d['why'], len(d['cube']), len(d['children']), d['secs'], r, v,
                       '%.0f' % ts, '%.0f' % tt, heap, fsha, e if v != 'VERIFIED' else '']
            with lock:
                out.write('\t'.join(map(str, row)) + '\n'); out.flush(); cnt[0] += 1
                print(cnt[0], '\t'.join(map(str, row[:12])), flush=True)

    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(task, tasks))
    print('ALL TASKS DONE', flush=True)


def s3(a):
    """step 8: s>=3 case: regenerate F_A (must equal results/r49_s3.cnf), re-solve all 26 cubes and the
    coverage statement with CaDiCaL + cake_lpr."""
    os.makedirs(TMP, exist_ok=True)
    F = TMP + '/s3.cnf'
    subprocess.run([PY, 'scripts/gen.py', '49', '7', '--mode', 'rigid', '--symbreak', '--s3', '--slots', '-o', F],
                   check=True, stderr=subprocess.DEVNULL)
    same = open(F, 'rb').read() == open('results/r49_s3.cnf', 'rb').read()
    h = hashlib.sha256(open(F, 'rb').read()).hexdigest()
    cubes = [[int(t) for t in l.split()[:-1]] for l in open('results/cubes49_s3.txt') if l.strip() and not l.startswith('c')]
    nv, nc, body = read_base(F); os.remove(F)
    out = open(a.out, 'a')
    out.write('# F_A sha256=%s identical_to_results/r49_s3.cnf=%s cubes=%d\n' % (h, same, len(cubes))); out.flush()
    jobs = [('coverage', [], cubes)] + [('cube%d' % i, c, []) for i, c in enumerate(cubes)]

    def job(j):
        name, cube, ch = j
        heap = a.heap
        r, v, e, ts, tt, fsha = solve_check(nv, nc, body, cube, [[-x for x in c] for c in ch], heap, name)
        if r == 20 and v != 'VERIFIED':
            heap = 6000; r, v, e, ts, tt, fsha = solve_check(nv, nc, body, cube, [[-x for x in c] for c in ch], heap, name)
        row = [name, len(cube), len(ch), r, v, '%.0f' % ts, '%.0f' % tt, heap, fsha, e if v != 'VERIFIED' else '']
        with lock:
            out.write('\t'.join(map(str, row)) + '\n'); out.flush(); print('\t'.join(map(str, row[:8])), flush=True)
    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(job, jobs))
    print('S3 DONE', flush=True)


ap = argparse.ArgumentParser()
sp = ap.add_subparsers(dest='cmd')
p1 = sp.add_parser('select'); p1.add_argument('used'); p1.add_argument('out'); p1.add_argument('--seed', type=int, required=True)
p1.add_argument('--sample', type=int, default=300); p1.add_argument('--per-case', type=int, default=2); p1.add_argument('--top', type=int, default=20)
p2 = sp.add_parser('run'); p2.add_argument('sel'); p2.add_argument('out'); p2.add_argument('--workers', type=int, default=8); p2.add_argument('--heap', type=int, default=1200)
p2.add_argument('--gen', default='gen49', choices=['gen49', 'indep']); p2.add_argument('--tl', type=int, default=0)
p3 = sp.add_parser('s3'); p3.add_argument('out'); p3.add_argument('--workers', type=int, default=8); p3.add_argument('--heap', type=int, default=1200)
a = ap.parse_args()
{'select': select, 'run': run, 's3': s3}[a.cmd](a)
