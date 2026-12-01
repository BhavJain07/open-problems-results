#!/usr/bin/env python3
"""Validation suite for the Erdos #580 encoding (run with tools/venv python).

T1  totalizer (degree == d) projected models == all d-subsets, for m = 3..11
T2  full base without symmetry breaking == brute-force set of hosts (m = 3, 4)
T3  symmetry breaking CNF == direct predicate P(A) (A <=lex A^tau for every
    adjacent transposition tau of L or of S), exhaustively for m = 3, 4 and on
    random/positive samples for m = 5..11; plus the descent argument check
    (every orbit contains a P-host) exhaustively for m = 3, 4.
T4  discriminating end-to-end test at m = 3, 4 with degree d < m, where T-free
    hosts exist: brute-force count of T-free SB-hosts == model count of an
    independent eager encoding; CEGAR (NOLEAF) SAT/UNSAT == brute force.
T5  leaf-reattachment lemma on sampled hosts (m = 4, 5, 6): core embedding with
    leaf-parents in L  ==>  T embeds.
"""
import sys, os, itertools, random, subprocess, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen
from pysat.solvers import Cadical195

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(580)

# ------------------------------------------------ independent helpers
def edge_list(m):
    """documented variable order: x(u,v) u<v<m lexicographic, then y(u,s)."""
    E = []
    for u in range(m):
        for v in range(u + 1, m):
            E.append((u, v))
    for u in range(m):
        for s in range(m, 2 * m):
            E.append((u, s))
    return E  # var i+1 <-> E[i]

def adj_from_bits(m, E, bits):
    n = 2 * m
    A = [[0] * n for _ in range(n)]
    for i, (a, b) in enumerate(E):
        if bits[i]:
            A[a][b] = A[b][a] = 1
    return A

def degrees_ok(m, A, d):
    return all(sum(A[u]) == d for u in range(m))

def vec(A):
    n = len(A)
    return [A[i][j] for i in range(n) for j in range(i + 1, n)]

def permute(A, p):
    n = len(A)
    return [[A[p[a]][p[b]] for b in range(n)] for a in range(n)]

def transpositions(m):
    out = []
    for i in list(range(m - 1)) + list(range(m, 2 * m - 1)):
        p = list(range(2 * m)); p[i], p[i + 1] = p[i + 1], p[i]
        out.append(p)
    return out

def P(m, A, TS=None):
    TS = TS or transpositions(m)
    v = vec(A)
    return all(v <= vec(permute(A, p)) for p in TS)

def descend(m, A):
    TS = transpositions(m)
    while True:
        v = vec(A)
        for p in TS:
            B = permute(A, p)
            if vec(B) < v:
                A = B
                break
        else:
            return A

def contains_tree(A, tedges, k):
    """brute-force: does graph A contain tree (k vertices) as a subgraph."""
    n = len(A)
    tadj = [[] for _ in range(k)]
    for a, b in tedges:
        tadj[a].append(b); tadj[b].append(a)
    order = [0]; par = [-1]; seen = {0}
    for v in order:
        for w in tadj[v]:
            if w not in seen:
                seen.add(w); order.append(w); par.append(v)
    pos = {v: i for i, v in enumerate(order)}
    mp = [-1] * k; used = [False] * n
    def rec(i):
        if i == k:
            return True
        t = order[i]
        cands = range(n) if i == 0 else [h for h in range(n) if A[mp[par[i]]][h]]
        for h in cands:
            if not used[h]:
                used[h] = True; mp[t] = h
                if rec(i + 1):
                    return True
                used[h] = False
        mp[t] = -1
        return False
    return rec(0)

def project_models(clauses, nproj, limit=None):
    s = Cadical195(bootstrap_with=clauses)
    out = set()
    while s.solve():
        mdl = s.get_model()
        bits = tuple(1 if mdl[i] > 0 else 0 for i in range(nproj))
        out.add(bits)
        s.add_clause([-(i + 1) if bits[i] else (i + 1) for i in range(nproj)])
        if limit and len(out) >= limit:
            break
    s.delete()
    return out

def ok(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name, flush=True)
    if not cond:
        global FAILED
        FAILED = True

FAILED = False

# ------------------------------------------------ T1
def T1():
    for m in ([int(os.environ['VM'])] if os.environ.get('VM') else range(3, 13)):
        cnf = gen.CNF()
        xs = [cnf.new() for _ in range(2 * m - 1)]
        o = gen.totalizer(cnf, xs, m + 1)
        cnf.add([o[m]])
        if len(o) - 1 >= m + 1:
            cnf.add([-o[m + 1]])
        mods = project_models(cnf.cl, 2 * m - 1)
        good = all(sum(b) == m for b in mods) and len(mods) == math.comb(2 * m - 1, m)
        ok('T1 totalizer m=%d (%d models)' % (m, len(mods)), good)

# ------------------------------------------------ T2/T3
def all_hosts(m, d):
    E = edge_list(m)
    for bits in itertools.product((0, 1), repeat=len(E)):
        # quick degree filter
        A = adj_from_bits(m, E, bits)
        if degrees_ok(m, A, d):
            yield bits, A

def T2_T3_small():
    for m in (3, 4):
        E = edge_list(m); ne = len(E)
        hosts = {}
        # enumerate degree-ok hosts smartly: choose each L-row
        for bits, A in all_hosts_fast(m, m):
            hosts[bits] = A
        cnf, X, Y = gen.base_cnf(m, sb=False)
        mods = project_models(cnf.cl, ne)
        ok('T2 base(nosb) m=%d == brute (%d hosts)' % (m, len(hosts)), mods == set(hosts))
        cnf, X, Y = gen.base_cnf(m, sb=True)
        mods = project_models(cnf.cl, ne)
        TS = transpositions(m)
        want = {b for b, A in hosts.items() if P(m, A, TS)}
        ok('T3 base(sb) m=%d == degree-ok & P  (%d)' % (m, len(want)), mods == want)
        # every orbit meets P (descent), and P-set meets every orbit (explicit)
        allgood = all(P(m, descend(m, A), TS) for A in hosts.values())
        ok('T3 descent reaches P from every host m=%d' % m, allgood)

def all_hosts_fast(m, d):
    """degree-ok hosts for small m by brute force over all edge subsets."""
    E = edge_list(m); ne = len(E)
    inc = [[i for i, e in enumerate(E) if u in e] for u in range(m)]
    masks = [sum(1 << i for i in inc[u]) for u in range(m)]
    for x in range(1 << ne):
        if all(bin(x & mk).count('1') == d for mk in masks):
            bits = tuple((x >> i) & 1 for i in range(ne))
            yield bits, adj_from_bits(m, E, bits)

def T3_random():
    for m in ([int(os.environ['VM'])] if os.environ.get('VM') else range(5, 13)):
        E = edge_list(m); ne = len(E)
        cnf, X, Y = gen.base_cnf(m, sb=True, degcon=False)
        s = Cadical195(bootstrap_with=cnf.cl)
        TS = transpositions(m)
        agree = True; npos = 0
        for trial in range(300):
            bits = [random.random() < random.choice((0.2, 0.5, 0.8)) for _ in range(ne)]
            A = adj_from_bits(m, E, bits)
            if trial % 2:
                A = descend(m, A)
            bits = [A[a][b] for a, b in E]
            assum = [(i + 1) if bits[i] else -(i + 1) for i in range(ne)]
            r = s.solve(assumptions=assum)
            p = P(m, A, TS)
            npos += p
            if r != p:
                agree = False
        s.delete()
        ok('T3 sb CNF == P on 300 samples m=%d (%d positive)' % (m, npos), agree)

# ------------------------------------------------ T4
def eager_avoid(m, tedges, k):
    """independent eager encoding of 'host avoids T': for every injective map
    of T into the 2m vertices using only possible edges, forbid its edges."""
    E = edge_list(m); var = {}
    for i, (a, b) in enumerate(E):
        var[(a, b)] = var[(b, a)] = i + 1
    tadj = [[] for _ in range(k)]
    for a, b in tedges:
        tadj[a].append(b); tadj[b].append(a)
    order = [0]; par = [-1]; seen = {0}
    for v in order:
        for w in tadj[v]:
            if w not in seen:
                seen.add(w); order.append(w); par.append(v)
    n = 2 * m; out = set(); mp = {}
    def rec(i, used):
        if i == k:
            out.add(tuple(sorted(-var[(mp[order[j]], mp[par[j]])] for j in range(1, k))))
            return
        for h in range(n):
            if h in used:
                continue
            if i > 0 and (mp[par[i]], h) not in var:
                continue
            mp[order[i]] = h
            rec(i + 1, used | {h})
    rec(0, frozenset())
    return [list(c) for c in out]

def T4():
    cases = [(3, 2, 3), (4, 3, 4), (4, 2, 3), (4, 3, 3), (3, 1, 3), (3, 2, 4), (3, 2, 5), (4, 2, 4), (4, 2, 5), (4, 3, 5), (4, 3, 6), (4, 2, 6)]
    for m, d, k in cases:
        E = edge_list(m); ne = len(E)
        hosts = [A for b, A in all_hosts_fast(m, d)]
        TS = transpositions(m)
        cnf, X, Y = gen.base_cnf(m, sb=True, deg=d)
        base_path = '/tmp/e580_val_base_%d_%d.cnf' % (m, d)
        gen.write_cnf(cnf, base_path)
        for ti, te in enumerate(gen.all_trees(k)):
            brute = sum(1 for A in hosts if P(m, A, TS) and not contains_tree(A, te, k))
            av = eager_avoid(m, te, k)
            mods = project_models(cnf.cl + av, ne)
            es = ' '.join('%d-%d' % e for e in te)
            r = subprocess.run([os.path.join(HERE, 'cegar'), str(m), base_path, es, '/tmp/e580_val.avoid', '5'],
                               env=dict(os.environ, NOLEAF='1'), capture_output=True, text=True)
            cegar_sat = (r.returncode == 10)
            good = (len(mods) == brute) and (cegar_sat == (brute > 0))
            ok('T4 m=%d d=%d k=%d tree%d brute=%d eager=%d cegar_sat=%s' % (m, d, k, ti, brute, len(mods), cegar_sat), good)

# ------------------------------------------------ T5
def core_embeds_with_parents_in_L(A, m, te, k):
    tadj = [[] for _ in range(k)]
    for a, b in te:
        tadj[a].append(b); tadj[b].append(a)
    leaves = {v for v in range(k) if len(tadj[v]) == 1}
    core = [v for v in range(k) if v not in leaves]
    lp = {tadj[v][0] for v in leaves}
    if not core:
        return True
    cset = set(core)
    order = [core[0]]; par = [-1]; seen = {core[0]}
    for v in order:
        for w in tadj[v]:
            if w in cset and w not in seen:
                seen.add(w); order.append(w); par.append(v)
    n = len(A); mp = {}
    def rec(i, used):
        if i == len(order):
            return True
        t = order[i]
        for h in range(n):
            if h in used or (t in lp and h >= m):
                continue
            if i > 0 and not A[mp[par[i]]][h]:
                continue
            mp[t] = h
            if rec(i + 1, used | {h}):
                return True
        return False
    return rec(0, frozenset())

def T5():
    for m in (4, 5, 6):
        E = edge_list(m); ne = len(E)
        cnf, X, Y = gen.base_cnf(m, sb=False)
        s = Cadical195(bootstrap_with=cnf.cl)
        trees = gen.all_trees(m)
        viol = 0; tested = 0; applicable = 0
        for trial in range(150):
            assum = [random.choice((1, -1)) * (i + 1) for i in random.sample(range(ne), ne // 3)]
            if not s.solve(assumptions=assum):
                continue
            mdl = s.get_model()
            A = adj_from_bits(m, E, [mdl[i] > 0 for i in range(ne)])
            assert degrees_ok(m, A, m)
            for te in trees:
                tested += 1
                if core_embeds_with_parents_in_L(A, m, te, m):
                    applicable += 1
                    if not contains_tree(A, te, m):
                        viol += 1
        s.delete()
        ok('T5 leaf lemma m=%d: %d (host,tree) pairs, %d applicable, %d violations' % (m, tested, applicable, viol), viol == 0)

if __name__ == '__main__':
    which = sys.argv[1:] or ['T1', 'T2', 'T3r', 'T4', 'T5']
    if 'T1' in which: T1()
    if 'T2' in which: T2_T3_small()
    if 'T3r' in which: T3_random()
    if 'T4' in which: T4()
    if 'T5' in which: T5()
    print('ALL PASS' if not FAILED else 'SOME FAILURES')
