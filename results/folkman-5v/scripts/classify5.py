#!/usr/bin/env python3
"""For every graph H on 5 vertices (up to isomorphism) decide whether H is a subgraph of
some K4-free chordal graph (equivalently of a 'partial K3-forest').  By the girth Ramsey
theorem (Reiher-Rodl, Thm 1.6) every H failing this has F_e(3,...,3;H) existing for all r;
by Reiher-Rodl-Schacht Thm 1.3 every H passing it is forced in r-colour Ramsey graphs for
large r.  Also reports the weaker test 'subgraph of a K4-free graph all of whose 4-cycles
have a chord' (what n=4 in Thm 1.6 already gives)."""
import itertools
V = range(5); P = list(itertools.combinations(V, 2))
def canon(E):
    return min(tuple(sorted(tuple(sorted((p[u], p[v]))) for u, v in E)) for p in itertools.permutations(V))
def adj(E):
    A = {v: set() for v in V}
    for u, v in E: A[u].add(v); A[v].add(u)
    return A
def has_K4(E):
    A = adj(E)
    return any(all(y in A[x] for x, y in itertools.combinations(Q, 2)) for Q in itertools.combinations(V, 4))
def induced_cycle(E, k):
    A = adj(E)
    for Q in itertools.permutations(V, k):
        if Q[0] != min(Q): continue
        if all(Q[(i+1) % k] in A[Q[i]] for i in range(k)) and \
           all(Q[j] not in A[Q[i]] for i in range(k) for j in range(i+2, k) if not (i == 0 and j == k-1)):
            return True
    return False
def chordal_K4free(E): return not has_K4(E) and not induced_cycle(E, 4) and not induced_cycle(E, 5)
def c4chord_K4free(E): return not has_K4(E) and not induced_cycle(E, 4)
graphs = sorted({canon(E) for r in range(11) for E in itertools.combinations(P, r)}, key=lambda E: (len(E), E))
assert len(graphs) == 34
def in_class(E, test):
    rest = [p for p in P if p not in E]
    return any(test(list(E) + list(X)) for r in range(len(rest)+1) for X in itertools.combinations(rest, r))
names = {canon([(0,2),(0,3),(0,4),(1,2),(1,3),(1,4),(2,4)]): 'co-(P2+P3) [the open case]',
         canon([(0,1),(1,2),(2,3),(3,0),(4,0),(4,1),(4,2),(4,3)]): 'W5 = K1+C4',
         canon([(0,1),(0,2),(0,3),(0,4),(1,2),(2,3),(3,4)]): 'K1+P4 (gem)',
         canon([(0,1),(0,2),(0,3),(0,4),(1,2),(1,3),(1,4)]): 'B3 = K2+3K1',
         canon([(0,1),(1,2),(2,3),(3,4),(4,0)]): 'C5', canon([(0,1),(1,2),(2,3),(3,0)]): 'C4+K1',
         canon(P): 'K5'}
cnt = 0
for E in graphs:
    a = in_class(E, chordal_K4free); b = in_class(E, c4chord_K4free)
    tag = names.get(E, '')
    if not a:
        cnt += 1
        print('NOT in any K4-free chordal graph  (edges=%2d, K4=%s, in K4-free C4-chorded: %s) %s %s' % (len(E), has_K4(E), b, E, tag))
print('total graphs not contained:', cnt)
for E in graphs:
    if in_class(E, chordal_K4free) and E in names: print('contained:', names[E])

# ---- rigorous r=2 classification via monotonicity: every contained graph is a subgraph of gem or B3
gem = [(0,1),(0,2),(0,3),(0,4),(1,2),(2,3),(3,4)]
B3 = [(0,1),(0,2),(0,3),(0,4),(1,2),(1,3),(1,4)]
def subgraph_of(E, F):
    Fs = {tuple(sorted(e)) for e in F}
    return any(all(tuple(sorted((p[u], p[v]))) in Fs for u, v in E) for p in itertools.permutations(V))
Hc = [(0,2),(0,3),(0,4),(1,2),(1,3),(1,4),(2,4)]; K4 = [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]
ok = True
for E in graphs:
    c = in_class(E, chordal_K4free)
    sub = subgraph_of(E, gem) or subgraph_of(E, B3)
    contains = subgraph_of(K4, E) or subgraph_of(Hc, E)
    if c != sub or c == contains: ok = False; print('MISMATCH', E)
print('classification check (contained <=> subgraph of gem or B3 <=> contains neither K4 nor co-(P2+P3)):', ok)

# ---- equivalently: H has a K4 minor (treewidth >= 3)
def has_K4_minor(E):
    A = adj(E)
    def connected(S):
        S = set(S); 
        if not S: return False
        st = [next(iter(S))]; seen = set(st)
        while st:
            u = st.pop()
            for w in A[u] & S:
                if w not in seen: seen.add(w); st.append(w)
        return seen == S
    for lab in itertools.product(range(5), repeat=5):   # 4 = unused
        B = [[v for v in V if lab[v] == i] for i in range(4)]
        if all(connected(b) for b in B) and all(any(w in A[u] for u in B[i] for w in B[j]) for i in range(4) for j in range(i+1, 4)):
            return True
    return False
print('criterion <=> K4 minor on all 34 graphs:', all((not in_class(E, chordal_K4free)) == has_K4_minor(E) for E in graphs))
