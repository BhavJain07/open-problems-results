"""build full CNF (base + avoidance clauses) for (M, tree) the way certify.sh does; print sha256 and record match."""
import sys, gzip, os, hashlib, json
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs')
M, t, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
base = [l for l in open(f'{R}/base{M}.cnf') if not l.startswith(('c', 'p'))]
NV = int([l for l in open(f'{R}/base{M}.cnf') if l.startswith('p')][0].split()[2])
p = f'{R}/m{M}/t{t}.avoid'
f = gzip.open(p + '.gz', 'rt') if os.path.exists(p + '.gz') else open(p)
av = [l[:l.index(' m ')].rstrip(' ') + '\n' for l in f if not l.startswith('c')]
txt = f'p cnf {NV} {len(base) + len(av)}\n' + ''.join(base) + ''.join(av)
open(out, 'w').write(txt)
h = hashlib.sha256(txt.encode()).hexdigest()
recs = [json.loads(l) for l in open(f'{R}/cert_m{M}.jsonl')]
print(h, any(r['tree'] == t and r['cnf_sha256'] == h for r in recs))
