#!/usr/bin/env python3
"""Simple lookahead cuber (march-style, written for this project; no external code).

Given a CNF and a starting cube (list of literals), build a binary decision tree:
at each node, unit-propagate the node's assumptions with CaDiCaL (pysat .propagate),
evaluate candidate variables by propagating both polarities (failed literals are
fixed immediately), branch on the variable maximising (np+1)*(nn+1), and stop when
the node's depth reaches --depth or the node has >= --cutoff assigned candidates.
Leaves (and refuted nodes, marked 'refuted') are written one per line as DIMACS cubes.
The leaves of a decision tree cover the root cube; scripts/complement_check.sh can
verify this mechanically.

usage: lacube.py cnf cubesfile idx --depth D [--cand adjacency-var-range] > leaves.txt
"""
import sys, argparse, time
from pysat.formula import CNF
from pysat.solvers import Cadical153

ap = argparse.ArgumentParser()
ap.add_argument('cnf'); ap.add_argument('cubes'); ap.add_argument('idx', type=int)
ap.add_argument('--depth', type=int, default=8)
ap.add_argument('--nvar', type=int, default=1176, help='adjacency vars are 1..nvar')
ap.add_argument('--maxcand', type=int, default=400)
a = ap.parse_args()

f = CNF(from_file=a.cnf)
root = [int(t) for t in [l for l in open(a.cubes) if not l.startswith('c')][a.idx].split()[:-1]]
S = Cadical153(bootstrap_with=f.clauses)

def prop(assum):
    ok, lits = S.propagate(assumptions=assum)
    return ok, lits

leaves = []; nodes = 0; t0 = time.time()
# variables free at the root (both polarities propagate without conflict and the var is not implied)
okr, lr = prop(root)
impl = set(abs(l) for l in lr)
FREE = []
for v in range(1, a.nvar + 1):
    if v in impl: continue
    if prop(root + [v])[0] and prop(root + [-v])[0]: FREE.append(v)
print('c %d free adjacency vars at root' % len(FREE), file=sys.stderr)
def node(assum, depth):
    global nodes
    nodes += 1
    ok, lits = prop(assum)
    if not ok:
        leaves.append((assum, 'refuted')); return
    if depth >= a.depth:
        leaves.append((assum, 'leaf')); return
    assigned = set(abs(l) for l in lits)
    cand = [v for v in FREE if v not in assigned]
    if not cand:
        leaves.append((assum, 'leaf')); return
    # preselect: limit number of candidates (take all if small)
    cand = cand[:a.maxcand] if len(cand) > a.maxcand else cand
    base = len(lits)
    best = None; forced = []
    for v in cand:
        okp, lp = prop(assum + forced + [v])
        okn, ln = prop(assum + forced + [-v])
        if not okp and not okn:
            leaves.append((assum + forced, 'refuted')); return
        if not okp: forced.append(-v); continue
        if not okn: forced.append(v); continue
        sc = (len(lp) - base + 1) * (len(ln) - base + 1)
        if best is None or sc > best[0]: best = (sc, v)
    if best is None:
        node(assum + forced, a.depth); return
    v = best[1]
    node(assum + forced + [v], depth + 1)
    node(assum + forced + [-v], depth + 1)

node(root, 0)
for assum, kind in leaves:
    print(' '.join(map(str, assum)) + ' 0')
print('c %d leaves (%d refuted), %d nodes, %.1fs' % (len(leaves), sum(1 for _, k in leaves if k == 'refuted'), nodes, time.time() - t0), file=sys.stderr)
