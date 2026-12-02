#!/usr/bin/env python3
"""Soundness test for the lex-leader symmetry breaking of gen46.py --sym.
Uses the satisfiable group-invariant relaxation (--weaken). For random solutions G of the
relaxed instance WITHOUT symmetry breaking:
  1. repeatedly replace G by g^{-1}.G (i.e. H(p,q) = G(g p, g q)) for listed elements g
     whenever that is lexicographically smaller on the lex prefix order (descent);
  2. after every step check that the new graph still satisfies the relaxed base CNF
     (so each listed g really maps solutions to solutions);
  3. at the end check that the graph satisfies the relaxed CNF WITH symmetry breaking.
usage: test46_sym.py base.cnf sym.cnf group.txt trials"""
import sys, random, ast
from pysat.formula import CNF
from pysat.solvers import Cadical153
base, sym, grp, trials = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
n = int(sys.argv[5]) if len(sys.argv) > 5 else 46
h0 = int(sys.argv[6]) if len(sys.argv) > 6 else 8
def var(i, j):
    if i > j: i, j = j, i
    return i * n - i * (i + 1) // 2 + (j - i - 1) + 1
G = ast.literal_eval(open(grp).read()); gens = G['gens']; order = G['order']
B = CNF(from_file=base); S = CNF(from_file=sym)
sb = Cadical153(bootstrap_with=B.clauses)
def units(E):
    return [var(i, j) if (i, j) in E else -var(i, j) for i in range(n) for j in range(i + 1, n)]
def vec(E):
    return [1 if (min(p, q), max(p, q)) in E else 0 for p, q in order]
def act(g, E):  # H(p,q) = G(g p, g q)  ->  edge (p,q) in H iff (g p, g q) in G
    inv = [0] * n
    for a_, b_ in enumerate(g): inv[b_] = a_
    return {tuple(sorted((inv[p], inv[q]))) for p, q in E}
ok = 0; steps_total = 0
for t in range(trials):
    vs = random.sample([var(i, j) for i in range(h0, n) for j in range(i + 1, n)], random.randint(0, 4))
    assum = [v if random.random() < 0.5 else -v for v in vs]
    if not sb.solve(assumptions=assum): continue
    m = set(l for l in sb.get_model() if l > 0)
    E = {(i, j) for i in range(n) for j in range(i + 1, n) if var(i, j) in m}
    improved = True; steps = 0
    while improved:
        improved = False
        for g in gens:
            H = act(g, E)
            if vec(H) < vec(E):
                assert sb.solve(assumptions=units(H)), 'group element does not preserve the base instance'
                E = H; improved = True; steps += 1
                break
    s2 = Cadical153(bootstrap_with=S.clauses)
    r = s2.solve(assumptions=units(E)); s2.delete()
    if not r:
        print('FAIL: descended graph violates the symmetry-broken CNF'); sys.exit(1)
    ok += 1; steps_total += steps
print('%d/%d solutions passed (total descent steps %d)' % (ok, trials, steps_total))
