"""Build an order-8 positive-control data set in Smallsemi data8 format.

Picks 100 random library entries S (seeded), adds a random relabelling sigma(S) of each (sigma maps an
idempotent of S to element 0, so that the stored 0*0 = 0 convention holds), and 100 further random
entries.  Writes <out>/data8/8diag<d>.gl.gz files and <out>/diag_index.txt (same format as the real data),
plus <out>/expected_pairs.txt: all pairs of objects (control index, op) whose semigroups are isomorphic,
computed here by an independent backtracking isomorphism test.  Own decoder (third implementation).
Usage: python3 -I gen_controls.py <real data8 dir> <real diag_index> <out dir> <seed>"""
import gzip, os, random, sys, itertools
src, idx, out, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
rng = random.Random(seed)
index = [l.split() for l in open(idx)]
index = [(d, int(a), int(b)) for d, a, b in index]
total = index[-1][2]
def decode(g):
    for d, a, b in index:
        if a <= g < b:
            lines = gzip.open(os.path.join(src, '8diag%s.gl.gz' % d), 'rt').read().split('\n')
            assert lines[0].startswith('#')
            L = lines[1:57]
            nr = g - a
            t = [[0]*8 for _ in range(8)]
            for i in range(8): t[i][i] = int(d[i]) - 1
            for i in range(1, 8):
                for k in range(1, 9):
                    pos = 1 + k + 9*(i-1)          # 1-based flat position
                    r, c = divmod(pos - 1, 8)
                    t[r][c] = ord(L[k + 8*(i-1) - 1][nr]) - 48
            return t
    raise ValueError(g)
def assoc(t): return all(t[t[x][y]][z] == t[x][t[y][z]] for x in range(8) for y in range(8) for z in range(8))
picks = set()
while len(picks) < 200:
    g = rng.randrange(total)
    t = decode(g)
    if len({v for row in t for v in row}) == 1: continue   # skip null semigroup
    picks.add(g)
picks = sorted(picks); planted = picks[:100]; others = picks[100:]
objs = []   # (description, table)
for g in planted:
    t = decode(g); assert assoc(t)
    idem = [x for x in range(8) if t[x][x] == x]
    e = rng.choice(idem)
    rest = [x for x in range(8) if x != e]; rng.shuffle(rest)
    sig = {e: 0}; 
    for i, x in enumerate(rest): sig[x] = i + 1
    t2 = [[0]*8 for _ in range(8)]
    for x in range(8):
        for y in range(8): t2[sig[x]][sig[y]] = sig[t[x][y]]
    assert t2[0][0] == 0 and assoc(t2)
    objs.append(('lib%d' % g, t)); objs.append(('relab%d' % g, t2))
for g in others:
    t = decode(g); objs.append(('lib%d' % g, t))
# group by diagonal, write files
by = {}
for i, (desc, t) in enumerate(objs):
    d = ''.join(str(t[x][x] + 1) for x in range(8)); by.setdefault(d, []).append(i)
os.makedirs(os.path.join(out, 'data8'), exist_ok=True)
gidx = {}; e0 = 0; ix = []
for d in sorted(by):
    members = by[d]
    lines = []
    for i in range(1, 8):
        for k in range(1, 9):
            pos = 1 + k + 9*(i-1); r, c = divmod(pos - 1, 8)
            lines.append(''.join(chr(objs[m][1][r][c] + 48) for m in members))
    with gzip.open(os.path.join(out, 'data8', '8diag%s.gl.gz' % d), 'wt') as f:
        f.write('#_control_data\n' + '\n'.join(lines) + '\n')
    for j, m in enumerate(members): gidx[m] = e0 + j
    ix.append('%s %d %d' % (d, e0, e0 + len(members))); e0 += len(members)
open(os.path.join(out, 'diag_index.txt'), 'w').write('\n'.join(ix) + '\n')
# expected isomorphic pairs among objects (g, op)
def tr(t): return [[t[y][x] for y in range(8)] for x in range(8)]
def inv(t, x): return (t[x][x] == x, sum(t[x][y] == x for y in range(8)), sum(t[y][x] == x for y in range(8)), sum(t[y][w] == x for y in range(8) for w in range(8)), len({t[x][y] for y in range(8)}), len({t[y][x] for y in range(8)}))
def iso(a, b):
    ia = [inv(a, x) for x in range(8)]; ib = [inv(b, x) for x in range(8)]
    if sorted(ia) != sorted(ib): return False
    m = [-1]*8; used = [False]*8
    def bt(i):
        if i == 8: return all(m[a[x][y]] == b[m[x]][m[y]] for x in range(8) for y in range(8))
        for v in range(8):
            if not used[v] and ia[i] == ib[v]:
                m[i] = v; used[v] = True
                ok = all((a[i][j] > i or m[a[i][j]] == b[v][m[j]]) and (a[j][i] > i or m[a[j][i]] == b[m[j]][v]) for j in range(i + 1))
                if ok and bt(i + 1): used[v] = False; return True
                used[v] = False
        return False
    return bt(0)
O = []
for i, (desc, t) in enumerate(objs):
    O.append((gidx[i], 0, t, desc)); O.append((gidx[i], 1, tr(t), desc + '^op'))
pairs = []
for a in range(len(O)):
    for b in range(a + 1, len(O)):
        if iso(O[a][2], O[b][2]):
            x, y = sorted([(O[a][0], O[a][1]), (O[b][0], O[b][1])])
            pairs.append('%d:%d %d:%d %s %s' % (x[0], x[1], y[0], y[1], O[a][3], O[b][3]))
open(os.path.join(out, 'expected_pairs.txt'), 'w').write('\n'.join(sorted(pairs)) + '\n')
print('objects', len(objs), 'files', len(ix), 'expected isomorphic pairs', len(pairs))
