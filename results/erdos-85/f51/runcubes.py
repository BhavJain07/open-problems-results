import sys, random, subprocess, time
cnf, cubes, ns, cap, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
C = [l.split()[:-1] for l in open(cubes) if not l.startswith('c')]
lines = open(cnf).read().split('\n'); hi = next(i for i,l in enumerate(lines) if l.startswith('p cnf'))
nv, nc = map(int, lines[hi].split()[2:4]); rest = '\n'.join(l for l in lines[hi+1:] if l)
r = random.Random(seed); pick = r.sample(range(len(C)), min(ns, len(C))); T = []; to = 0
for i in pick:
    c = C[i]
    open(cnf + '.c', 'w').write('p cnf %d %d\n%s\n%s' % (nv, nc + len(c), rest, ''.join('%s 0\n' % l for l in c)))
    t0 = time.time(); rc = subprocess.run(['timeout', str(cap), 'nice', '../tools/kissat/build/kissat', '-q', cnf + '.c'], stdout=subprocess.DEVNULL).returncode
    dt = time.time() - t0; T.append(dt); to += rc == 124
    print('cube %d len %d exit %d %.1fs' % (i, len(c), rc, dt), flush=True)
m = sum(T) / len(T)
print('cubes %d sampled %d mean %.1fs timeouts %d -> total >= %.2f CPU-h' % (len(C), len(T), m, to, len(C) * m / 3600))
