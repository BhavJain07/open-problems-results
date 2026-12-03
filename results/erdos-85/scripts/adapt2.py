#!/usr/bin/env python3
"""Adaptive cube-and-conquer with streamed LRAT certification and CHECKPOINTING (v2 of adapt.py).

Node = cube (list of literals) over a base CNF.  For a node, a worker writes CNF + cube units,
runs CaDiCaL (-t TL) with an LRAT proof written into a FIFO that lrat-check reads concurrently
(no proof on disk).  'VERIFIED' only if lrat-check prints 'c VERIFIED' (it requires the empty
clause).  On time-out the node is split by scripts/lacube.py (depth d); the coverage
"CNF + node + AND_i (not child_i) is UNSAT" is certified the same way, then the children are queued.

Log files in OUT (append-only, one record per line, cube = space-separated literals):
  nodes.txt     : <STATUS> <info> | <cube>        STATUS in VERIFIED, SPLIT, SAT, NOTVERIFIED
                  (older adapt.py lines '<id> <STATUS> ... | <cube>' are also understood)
  children.txt  : <parent cube> || <child cube>
Restart: a cube is RESOLVED if it has a VERIFIED record, or a SPLIT record with
coverage=VERIFIED whose recorded children are all RESOLVED.  Only unresolved cubes are queued.
usage: adapt2.py base.cnf roots.txt OUT --workers P --tl L --depth d
"""
import sys, os, subprocess, argparse, tempfile, threading, queue, time
ap = argparse.ArgumentParser()
ap.add_argument('cnf'); ap.add_argument('roots'); ap.add_argument('out')
ap.add_argument('--workers', type=int, default=2); ap.add_argument('--tl', type=int, default=300)
ap.add_argument('--depth', type=int, default=6); ap.add_argument('--maxtl', type=int, default=7200)
a = ap.parse_args()
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAD = D + '/tools/cadical/build/cadical'; LC = D + '/tools/drat-trim/lrat-check'
PY = D + '/tools/venv/bin/python'; LAC = D + '/scripts/lacube.py'
os.makedirs(a.out, exist_ok=True)
NODES = os.path.join(a.out, 'nodes.txt'); CHILD = os.path.join(a.out, 'children.txt')

def key(c): return frozenset(c)
def parse_cube(s): return [int(t) for t in s.split()]
# ---- load checkpoint
VER = set(); SPL = set(); KIDS = {}
if os.path.exists(NODES):
    for l in open(NODES):
        if '|' not in l: continue
        head, cube = l.rsplit('|', 1)
        tok = head.split()
        if not tok: continue
        st = tok[1] if tok[0].isdigit() and len(tok) > 1 else tok[0]
        k = key(parse_cube(cube))
        if st == 'VERIFIED': VER.add(k)
        elif st == 'SPLIT' and 'coverage=VERIFIED' in head: SPL.add(k)
if os.path.exists(CHILD):
    for l in open(CHILD):
        if '||' not in l: continue
        p, c = l.split('||')
        KIDS.setdefault(key(parse_cube(p)), []).append(parse_cube(c))

lines = open(a.cnf).read().split('\n')
hdr = [l for l in lines if l.startswith('p cnf')][0].split()
NV, NC = int(hdr[2]), int(hdr[3])
body = '\n'.join(l for l in lines if l and not l.startswith('p') and not l.startswith('c')) + '\n'
del lines
lock = threading.Lock()
def log(fn, s):
    with lock:
        with open(fn, 'a') as f: f.write(s + '\n')
def write_cnf(path, units, extra=()):
    with open(path, 'w') as f:
        f.write('p cnf %d %d\n' % (NV, NC + len(units) + len(extra)))
        f.write(body)
        for u in units: f.write('%d 0\n' % u)
        for c in extra: f.write(' '.join(map(str, c)) + ' 0\n')
def refute(units, extra, tl):
    T = tempfile.mkdtemp(prefix='e85ad.', dir='/tmp')
    try:
        f = T + '/f.cnf'; p = T + '/p.lrat'
        write_cnf(f, units, extra); os.mkfifo(p)
        chk = subprocess.Popen([LC, f, p], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        t0 = time.time()
        r = subprocess.run([CAD, '-q', '-t', str(tl), '--lrat=true', '--binary=false', f, p],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        st = time.time() - t0
        try: out, _ = chk.communicate(timeout=7200)
        except subprocess.TimeoutExpired: chk.kill(); out = b''
        if r.returncode == 10:
            open(os.path.join(a.out, 'SAT_%d.out' % int(time.time())), 'wb').write(r.stdout)
            return 10, 'SAT solve=%.0fs' % st
        if r.returncode != 20: return r.returncode, 'timeout solve=%.0fs' % st
        ok = 'c VERIFIED' in out.replace(b'\r', b'').decode(errors='ignore').split('\n')
        return (20 if ok else 99), '%s(lrat-stream) solve+check=%.0fs' % ('VERIFIED' if ok else 'NOTVERIFIED', time.time() - t0)
    finally:
        subprocess.run(['rm', '-rf', T])
def split(units):
    T = tempfile.mkdtemp(prefix='e85sp.', dir='/tmp')
    try:
        cf = T + '/c.txt'; open(cf, 'w').write(' '.join(map(str, units)) + ' 0\n')
        r = subprocess.run([PY, LAC, a.cnf, cf, '0', '--depth', str(a.depth), '--maxcand', '300'],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        return [[int(t) for t in l.split()[:-1]] for l in r.stdout.decode().split('\n') if l.strip() and not l.startswith('c')]
    finally:
        subprocess.run(['rm', '-rf', T])
Q = queue.Queue(); pending = [0]; satflag = [False]
def push(units, tl):
    with lock: pending[0] += 1
    Q.put((units, tl))
def resolve(c):
    k = key(c)
    if k in VER: return
    if k in SPL and k in KIDS:
        for ch in KIDS[k]: resolve(ch)
        return
    push(c, a.tl)
for l in open(a.roots):
    l = l.strip()
    if l and not l.startswith('c'): resolve([int(t) for t in l.split()[:-1]])
print('queued %d unresolved cubes' % pending[0], flush=True)
def worker():
    while True:
        item = Q.get()
        if item is None: return
        units, tl = item; cs = ' '.join(map(str, units))
        r, info = refute(units, [], tl)
        if r == 20: log(NODES, 'VERIFIED %s | %s' % (info, cs))
        elif r == 10:
            satflag[0] = True; log(NODES, 'SAT %s | %s' % (info, cs))
        elif r == 99: log(NODES, 'NOTVERIFIED %s | %s' % (info, cs))
        else:
            ch = split(units)
            if len(ch) <= 1:
                log(NODES, 'RETRY %s | %s' % (info, cs)); push(units, min(a.maxtl, tl * 4))
            else:
                for c in ch: log(CHILD, '%s || %s' % (cs, ' '.join(map(str, c))))
                rc, ci = refute(units, [[-x for x in c] for c in ch], 7200)
                log(NODES, 'SPLIT %d children coverage=%s %s | %s' % (len(ch), 'VERIFIED' if rc == 20 else 'FAILED(%d)' % rc, ci, cs))
                if rc == 20:
                    for c in ch: push(c, tl)
                else:
                    push(units, min(a.maxtl, tl * 4))
        with lock:
            pending[0] -= 1
            if pending[0] == 0:
                for _ in range(a.workers): Q.put(None)
if pending[0] == 0:
    log(NODES, 'DONE sat=False (all roots resolved from checkpoint)'); sys.exit(0)
ths = [threading.Thread(target=worker) for _ in range(a.workers)]
for t in ths: t.start()
for t in ths: t.join()
log(NODES, 'DONE sat=%s' % satflag[0])
