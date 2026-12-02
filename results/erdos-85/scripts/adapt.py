#!/usr/bin/env python3
"""Adaptive cube-and-conquer with DRAT certification.

Each node is a cube (list of literals) over a base CNF.  A worker writes CNF+cube units, runs
kissat (time limit L) with a DRAT proof; if UNSAT it checks the proof with drat-trim and records
the node as VERIFIED.  If the time limit is hit, the node is split with scripts/lacube.py
(depth d) into children, and the coverage of the node by its children is certified:
CNF + node units + (negation of every child) is refuted with a drat-trim-checked DRAT proof.
A SAT answer is saved and reported immediately.
Every node record goes to OUT/nodes.txt as:  <id> <status> <info> | <cube literals>
usage: adapt.py base.cnf roots.txt OUT --workers P --tl L --depth d
"""
import sys, os, subprocess, argparse, tempfile, threading, queue, time, hashlib
ap = argparse.ArgumentParser()
ap.add_argument('cnf'); ap.add_argument('roots'); ap.add_argument('out')
ap.add_argument('--workers', type=int, default=2); ap.add_argument('--tl', type=int, default=60)
ap.add_argument('--depth', type=int, default=4); ap.add_argument('--maxtl', type=int, default=3600)
a = ap.parse_args()
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIS = D + '/tools/kissat/build/kissat'; DT = D + '/tools/drat-trim/drat-trim'
CAD = D + '/tools/cadical/build/cadical'; LC = D + '/tools/drat-trim/lrat-check'
PY = D + '/tools/venv/bin/python'; LAC = D + '/scripts/lacube.py'
os.makedirs(a.out, exist_ok=True)
lines = open(a.cnf).read().split('\n')
hdr = [l for l in lines if l.startswith('p cnf')][0].split()
NV, NC = int(hdr[2]), int(hdr[3])
body = '\n'.join(l for l in lines if l and not l.startswith('p') and not l.startswith('c')) + '\n'
del lines
lock = threading.Lock()
rec = open(os.path.join(a.out, 'nodes.txt'), 'a')
def log(s):
    with lock:
        rec.write(s + '\n'); rec.flush()
def write_cnf(path, units, extra=()):
    with open(path, 'w') as f:
        f.write('p cnf %d %d\n' % (NV, NC + len(units) + len(extra)))
        f.write(body)
        for u in units: f.write('%d 0\n' % u)
        for c in extra: f.write(' '.join(map(str, c)) + ' 0\n')
def refute(units, extra, tl):
    """CaDiCaL with an LRAT proof streamed through a FIFO into lrat-check (no proof on disk).
    returns (exit, info); exit 20 only if lrat-check prints 'c VERIFIED' (empty clause derived)."""
    T = tempfile.mkdtemp(prefix='e85ad.', dir='/tmp')
    try:
        f = T + '/f.cnf'; p = T + '/p.lrat'
        write_cnf(f, units, extra)
        os.mkfifo(p)
        chk = subprocess.Popen([LC, f, p], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        t0 = time.time()
        r = subprocess.run([CAD, '-q', '-t', str(tl), '--lrat=true', '--binary=false', f, p],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        st = time.time() - t0
        try:
            out, _ = chk.communicate(timeout=7200)
        except subprocess.TimeoutExpired:
            chk.kill(); out = b''
        if r.returncode == 10:
            open(os.path.join(a.out, 'SAT_%d.out' % int(time.time())), 'wb').write(r.stdout)
            return 10, 'SAT solve=%.0fs' % st
        if r.returncode != 20:
            return r.returncode, 'timeout solve=%.0fs' % st
        lines_ = out.replace(b'\r', b'').decode(errors='ignore').split('\n')
        ok = 'c VERIFIED' in lines_
        return (20 if ok else 99), '%s(lrat-stream) solve+check=%.0fs' % ('VERIFIED' if ok else 'NOTVERIFIED', time.time() - t0)
    finally:
        subprocess.run(['rm', '-rf', T])
def split(units):
    T = tempfile.mkdtemp(prefix='e85sp.', dir='/tmp')
    try:
        cf = T + '/c.txt'; open(cf, 'w').write(' '.join(map(str, units)) + ' 0\n')
        r = subprocess.run([PY, LAC, a.cnf, cf, '0', '--depth', str(a.depth), '--maxcand', '300'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        ch = []
        for l in r.stdout.decode().split('\n'):
            l = l.strip()
            if l and not l.startswith('c'): ch.append([int(t) for t in l.split()[:-1]])
        return ch
    finally:
        subprocess.run(['rm', '-rf', T])
Q = queue.Queue(); counter = [0]; pending = [0]; satflag = [False]
def push(units, tl):
    with lock:
        counter[0] += 1; nid = counter[0]; pending[0] += 1
    Q.put((nid, units, tl))
for l in open(a.roots):
    l = l.strip()
    if l and not l.startswith('c'): push([int(t) for t in l.split()[:-1]], a.tl)
def worker():
    while True:
        item = Q.get()
        if item is None: return
        nid, units, tl = item
        r, info = refute(units, [], tl)
        if r == 20:
            log('%d VERIFIED %s | %s' % (nid, info, ' '.join(map(str, units))))
        elif r == 10:
            satflag[0] = True; log('%d SAT %s | %s' % (nid, info, ' '.join(map(str, units))))
        elif r == 99:
            log('%d NOTVERIFIED %s | %s' % (nid, info, ' '.join(map(str, units))))
        else:
            ch = split(units)
            if len(ch) <= 1:
                # could not split: retry with a longer limit
                log('%d RETRY %s | %s' % (nid, info, ' '.join(map(str, units))))
                with lock: pending[0] += 1
                Q.put((nid, units, min(a.maxtl, tl * 4)))
            else:
                rc, ci = refute(units, [[-l for l in c] for c in ch], 3600)
                log('%d SPLIT %d children coverage=%s %s | %s' % (nid, len(ch), 'VERIFIED' if rc == 20 else 'FAILED(%d)' % rc, ci, ' '.join(map(str, units))))
                with lock:
                    with open(os.path.join(a.out, 'children.txt'), 'a') as cf:
                        for c in ch: cf.write('%d | %s\n' % (nid, ' '.join(map(str, c))))
                for c in ch: push(c, tl)
        with lock:
            pending[0] -= 1
            if pending[0] == 0:
                for _ in range(a.workers): Q.put(None)
ths = [threading.Thread(target=worker) for _ in range(a.workers)]
for t in ths: t.start()
for t in ths: t.join()
log('DONE sat=%s' % satflag[0])
