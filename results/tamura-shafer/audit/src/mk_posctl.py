# Build a positive-control table file: base library (or a random subset) + relabelled copies.
import sys, random
tf, sdf, n, out, ncopy, nsub, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
random.seed(seed); nn = n*n
T = open(tf,'rb').read(); sd = open(sdf,'rb').read(); N = len(T)//nn
idx = list(range(N)) if nsub <= 0 else sorted(random.sample(range(N), nsub))
copies = random.sample(idx, ncopy)
out_t = bytearray(); objs = 0; mapping = []
for k in idx: out_t += T[k*nn:(k+1)*nn]; objs += 1 if sd[k] else 2
for j, k in enumerate(copies):
    t = T[k*nn:(k+1)*nn]; s = list(range(n))
    while s == list(range(n)): random.shuffle(s)
    t2 = bytearray(nn)
    for a in range(n):
        for b in range(n): t2[s[a]*n+s[b]] = s[t[a*n+b]]
    out_t += t2; objs += 1 if sd[k] else 2
    mapping.append((idx.index(k), len(idx)+j, sd[k]))
open(out,'wb').write(out_t)
with open(out+'.map','w') as f:
    for a,b,s in mapping: f.write(f"{a} {b} {s}\n")
print("entries", len(idx)+ncopy, "objects", objs, "expected_iso_pairs", sum(1 if s else 2 for _,_,s in mapping))
