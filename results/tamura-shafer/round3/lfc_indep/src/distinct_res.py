# list distinct (up to isomorphism) A-blocks of RESIDUAL records in an order-n stream
# (generic 3-nil canonical form: min over permutations of A of the value-relabelled A x A block)
import sys, itertools
fn, outfn = sys.argv[1], sys.argv[2]
res = {}
for line in open(outfn):
    p = line.split()
    if len(p) > 1 and p[1] == 'RESIDUAL': res[int(p[0])] = line.strip()
data = open(fn, 'rb').read()
pos, rec, seen = 0, 0, {}
while pos < len(data):
    n = data[pos]; t = data[pos+1:pos+1+n*n]; pos += 1 + n*n
    if rec in res:
        z = t[t[0]*n]
        A = [x for x in range(n) if any(t[x*n+y] != z or t[y*n+x] != z for y in range(n))]
        best = None
        for perm in itertools.permutations(A):
            lab = {z: 0}; s = []
            for x in perm:
                for y in perm:
                    v = t[x*n+y]
                    if v not in lab: lab[v] = len(lab)
                    s.append(lab[v])
            s = tuple(s)
            if best is None or s < best: best = s
        seen.setdefault(best, []).append(rec)
    rec += 1
for k, v in seen.items():
    print('A-block', k, 'count', len(v), 'example rec', v[0], '::', res[v[0]][:400])
