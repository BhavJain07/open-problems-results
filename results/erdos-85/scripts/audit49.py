#!/usr/bin/env python3
"""Summarise the certification state of the 126 s=1 m-vector cases of n=49 plus the s>=3 case.
A case is CERTIFIED if
  (a) DIRECT: results/cert49/summary.txt has a DIRECT ... s VERIFIED line, or
  (b) adapt run from the whole case (root ' 0') logged DONE with no SAT/NOTVERIFIED/FAILED lines, or
  (c) CNC tree (case49.sh, kissat+drat-trim leaves, coverage VERIFIED) where every leaf is VERIFIED
      either in results.txt or by an adapt run over remaining_roots.txt that logged DONE cleanly."""
import os, glob
R = 'results/cert49'
reps = [l.strip() for l in open('results/mvec_reps.txt') if l.strip()]
summ = open(R + '/summary.txt').read() if os.path.exists(R + '/summary.txt') else ''
def adapt_ok(d):
    f = d + '/adapt/nodes.txt'
    if not os.path.exists(f): return None
    L = open(f).read().split('\n')
    skip = 19 if os.path.exists(d + '/adapt/nodes_aborted_run1.txt') else 0
    L = [l for l in L[skip:] if l]
    done = any(l.startswith('DONE') for l in L)
    bad = [l for l in L if ' SAT ' in l or 'NOTVERIFIED' in l or 'FAILED' in l]
    ver = sum(1 for l in L if ' VERIFIED VERIFIED' in l)
    return done and not bad, ver, len(bad)
cert, partial, todo = [], [], []
for m in reps:
    d = R + '/' + m
    if ('%s DIRECT' % m) in summ and 's VERIFIED' in [x for x in summ.split('\n') if x.startswith(m + ' DIRECT')][0]:
        cert.append((m, 'direct')); continue
    if os.path.exists(d + '/leaves.txt'):
        comp = open(d + '/complement.txt').read() if os.path.exists(d + '/complement.txt') else ''
        nleaves = sum(1 for l in open(d + '/leaves.txt') if not l.startswith('c'))
        nver = sum(1 for l in open(d + '/results.txt') if ' VERIFIED' in l) if os.path.exists(d + '/results.txt') else 0
        a = adapt_ok(d)
        if 'VERIFIED' in comp and (nver == nleaves or (a and a[0])):
            cert.append((m, 'cnc')); continue
        partial.append((m, 'cnc leaves %d/%d by drat-trim, + adapt %s' % (nver, nleaves, a))); continue
    a = adapt_ok(d) if os.path.isdir(d) else None
    if a and a[0]: cert.append((m, 'adapt')); continue
    if a: partial.append((m, 'adapt running/incomplete %s' % (a,))); continue
    todo.append(m)
print('certified %d / %d' % (len(cert), len(reps)))
print('partial:', partial)
print('not started (%d):' % len(todo), ' '.join(todo))
