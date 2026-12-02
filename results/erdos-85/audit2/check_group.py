# Independent check: every lex generator preserves the fixed structure of gen46 (x units and m units),
# is a permutation, and the lex order is a duplicate-free list of H-pairs.
import ast, itertools, collections
G = ast.literal_eval(open('grp.txt').read())
gens, order = G['gens'], G['order']
n = 46
# rebuild fixed structure independently from LEMMA.md description
U = list(range(1, 8)); partner = {1: 2, 2: 1, 3: 4, 4: 3, 5: 6, 6: 5}
blocks = [list(range(8 + 5 * b, 13 + 5 * b)) for b in range(6)] + [list(range(38, 44))]
fixed = {}
def setf(i, j, v):
    e = (min(i, j), max(i, j))
    if e in fixed: assert fixed[e] == v, e
    fixed[e] = v
for j in range(1, n): setf(0, j, j in U)
for u in U:
    for w in range(1, n):
        if w != u: setf(u, w, (partner.get(u) == w) if w in U else (w in blocks[u - 1]))
for bi, B in enumerate(blocks):
    E = {(B[0], B[1]), (B[2], B[3])} | ({(B[4], B[5])} if bi == 6 else set())
    for p, q in itertools.combinations(B, 2): setf(p, q, (p, q) in E)
munits = {(0, 7)} | {(u, blocks[u - 1][4]) for u in range(1, 7)}
print('fixed pairs', len(fixed), 'gens', len(gens), 'order', len(order))
bad = 0
for g in gens:
    assert sorted(g) == list(range(n))
    for (i, j), v in fixed.items():
        e = (min(g[i], g[j]), max(g[i], g[j]))
        if fixed.get(e) != v: bad += 1
    if {tuple(sorted((g[i], g[j]))) for i, j in munits} != munits: bad += 1
print('violations', bad)
# order: pairs within H, no duplicates, no fixed pairs
ue = [tuple(sorted(p)) for p in order]
print('dups', len(ue) - len(set(ue)), 'fixed in order', sum(e in fixed for e in ue), 'min vertex', min(min(e) for e in ue))
# group generated: size
def compose(a, b): return tuple(a[b[i]] for i in range(n))
idt = tuple(range(n)); S = {idt}; frontier = [idt]
# size of generated group via Schreier-Sims would be nicer; just count pair-part elements distinct
print('distinct gens', len({tuple(g) for g in gens}))
