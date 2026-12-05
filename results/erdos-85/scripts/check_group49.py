#!/usr/bin/env python3
"""Mechanical check of Lemma 49inv for one or more m-vectors (independent of gen49.py's logic):
every listed g fixes 0, maps every pair with a prescribed value (fixed rows of 0..8, pairs inside
blocks) to a pair with the same prescribed value, and the lex order is the documented one.
usage: check_group49.py m [m ...]   (run from open-problems/erdos-85)"""
import sys, ast, subprocess, itertools, tempfile, os
n = 49; U = range(1, 9); part = lambda u: u + 1 if u % 2 else u - 1
blk = [list(range(9 + 5 * b, 14 + 5 * b)) for b in range(8)]
bof = {w: b for b in range(8) for w in blk[b]}
def prescribed(m):
    P = {}
    for j in range(1, n): P[(0, j)] = j in U
    for u in U:
        for w in range(1, n):
            if w != u: P[tuple(sorted((u, w)))] = (w == part(u)) if w in U else (w in blk[u - 1])
    for b in range(8):
        B = blk[b]; E = set()
        if m[b] >= 1: E.add((B[0], B[1]))
        if m[b] == 2: E.add((B[2], B[3]))
        for p, q in itertools.combinations(B, 2): P[(p, q)] = (p, q) in E
    return P
bad = 0
for ms in sys.argv[1:]:
    m = [int(c) for c in ms]
    fd, gf = tempfile.mkstemp(); os.close(fd)
    subprocess.run(['tools/venv/bin/python', 'scripts/gen49.py', '--mvec', ms, '--sym', '--dump-group', gf, '-o', '/dev/null'],
                   check=True, stderr=subprocess.DEVNULL)
    D = ast.literal_eval(open(gf).read()); os.remove(gf)
    gens, order = D['gens'], [tuple(e) for e in D['order']]
    P = prescribed(m)
    exp_order = [(p, q) for b in range(8) for c in range(b + 1, 8) if c != b ^ 1 for p in blk[b] for q in blk[c]][:400]
    ok_order = order == exp_order
    nbad = 0
    for g in gens:
        if sorted(g) != list(range(n)) or g[0] != 0 or g == list(range(n)): nbad += 1; continue
        for (p, q), v in P.items():
            k = tuple(sorted((g[p], g[q])))
            if P.get(k) != v: nbad += 1; break
    # expected count: stabiliser of m in P (minus identity) + in-block perms
    stab = 0
    for pp in itertools.permutations(range(4)):
        for fl in itertools.product([0, 1], repeat=4):
            img = {2 * r + s: 2 * pp[r] + (s ^ fl[r]) for r in range(4) for s in range(2)}
            if all(m[img[b]] == m[b] for b in range(8)): stab += 1
    inb = sum({0: 10, 1: 2 * 6 - 1, 2: 7}[x] for x in m)   # m=1: perms of 5 fixing edge {0,1}: 2*3! = 12, minus id
    exp = stab - 1 + inb
    print('%s gens=%d expected=%d order_ok=%s violations=%d' % (ms, len(gens), exp, ok_order, nbad))
    bad += nbad + (not ok_order) + (len(gens) != exp)
print('ALL OK' if bad == 0 else 'PROBLEMS: %d' % bad)
