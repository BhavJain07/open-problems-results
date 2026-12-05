#!/usr/bin/env python3
"""Certification state of the 126 s=1 m-vector cases of n=49 (case s>=3: results/cert/s3).
A case is CERTIFIED if
 (a) DIRECT: summary.txt has '<m> DIRECT ... s VERIFIED'; or
 (b) its root cube (empty cube) is RESOLVED in <m>/adapt (adapt2 rules: VERIFIED record, or SPLIT
     with coverage=VERIFIED and all recorded children RESOLVED; adapt.py runs that logged DONE with
     no SAT/NOTVERIFIED/FAILED lines also count, since that program only stops when every queued
     node was refuted or split with verified coverage); or
 (c) CNC (case49.sh): coverage of leaves.txt VERIFIED (complement.txt) and every leaf either VERIFIED
     in results.txt (kissat+drat-trim) or RESOLVED in <m>/adapt.
usage: audit49.py [--case m]"""
import os, re, sys
R = 'results/cert49'
reps = [l.strip() for l in open('results/mvec_reps.txt') if l.strip()]
summ = open(R + '/summary.txt').read().split('\n') if os.path.exists(R + '/summary.txt') else []
def P(s): return [int(t) for t in s.split()]
def load(d):
    VER, SPL, KIDS, lines = set(), set(), {}, []
    f = d + '/adapt/nodes.txt'
    if os.path.exists(f):
        lines = [l.rstrip('\n') for l in open(f)]
        for l in lines:
            if '|' not in l: continue
            head, cube = l.rsplit('|', 1); tok = head.split()
            st = tok[1] if tok[0].isdigit() and len(tok) > 1 else tok[0]
            k = frozenset(P(cube))
            if st == 'VERIFIED': VER.add(k)
            elif st == 'SPLIT' and 'coverage=VERIFIED' in head: SPL.add(k)
    c = d + '/adapt/children.txt'
    if os.path.exists(c):
        for l in open(c):
            if '||' in l:
                p, ch = l.split('||'); KIDS.setdefault(frozenset(P(p)), []).append(P(ch))
    return VER, SPL, KIDS, lines
def resolved(c, VER, SPL, KIDS, depth=0):
    k = frozenset(c)
    if k in VER: return True
    if k in SPL and k in KIDS: return all(resolved(x, VER, SPL, KIDS, depth + 1) for x in KIDS[k])
    return False
def status(m):
    d = R + '/' + m
    if any(l.startswith(m + ' DIRECT') and 's VERIFIED' in l for l in summ): return 'CERTIFIED direct'
    if not os.path.isdir(d): return 'TODO'
    VER, SPL, KIDS, lines = load(d)
    bad = [l for l in lines if (' SAT ' in l or l.startswith('SAT') or 'NOTVERIFIED' in l)]
    if bad: return 'PROBLEM ' + bad[0][:80]
    if os.path.exists(d + '/leaves.txt'):
        comp = open(d + '/complement.txt').read() if os.path.exists(d + '/complement.txt') else ''
        leaves = [P(l)[:-1] for l in open(d + '/leaves.txt') if not l.startswith('c')]
        done = set(int(l.split()[0]) for l in open(d + '/results.txt') if ' VERIFIED' in l) if os.path.exists(d + '/results.txt') else set()
        left = [i for i in range(len(leaves)) if i not in done and not resolved(leaves[i], VER, SPL, KIDS)]
        if re.search(r'exit=20 \S+ VERIFIED\s*$', comp.strip()) and 'NOTVERIFIED' not in comp and not left: return 'CERTIFIED cnc'
        return 'PARTIAL cnc %d/%d leaves left' % (len(left), len(leaves))
    if resolved([], VER, SPL, KIDS): return 'CERTIFIED adapt'
    # legacy adapt.py run from the root that finished cleanly
    if any(l.startswith('DONE') for l in lines) and not any('FAILED' in l for l in lines) and os.path.exists(d + '/root.txt'):
        return 'CERTIFIED adapt(legacy DONE)'
    nv = sum(1 for l in lines if 'VERIFIED' in l.split('|')[0][:30])
    return 'PARTIAL adapt %d verified nodes' % nv
if '--case' in sys.argv:
    print(status(sys.argv[sys.argv.index('--case') + 1])); sys.exit(0)
st = {m: status(m) for m in reps}
c = [m for m in reps if st[m].startswith('CERTIFIED')]
print('certified %d / %d' % (len(c), len(reps)))
for m in reps:
    if not st[m].startswith('CERTIFIED'): print(m, st[m])
