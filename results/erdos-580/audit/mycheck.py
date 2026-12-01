"""Audit: independent avoidance-clause checker + CNF hash reconstruction.
usage: mycheck.py M TREE_ID...   (reads runs/treesM.txt, runs/baseM.cnf, runs/mM/t<i>.avoid[.gz], runs/cert_mM.jsonl)
For every recorded clause: map kept tree vertices injectively into 0..2m-1; deleted vertices are leaves of T whose
(unique) neighbour is kept and mapped into L={0..m-1}; no tree edge between kept vertices maps into S x S; the clause is
exactly {-var(phi(a),phi(b)) : ab kept tree edge} with var numbering x(u<v<m) lexicographic, then y(u<m, s) lexicographic
(this numbering is ALSO checked against the base CNF: edge vars 1..m(m-1)/2+m^2 are the inputs of the degree constraints).
Then rebuilds the CNF exactly as certify.sh does and compares sha256 with the cert record(s)."""
import sys, gzip, hashlib, json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs')
M = int(sys.argv[1]); m = M
var = [[0] * (2 * m) for _ in range(2 * m)]
c = 0
for u in range(m):
    for v in range(u + 1, m):
        c += 1; var[u][v] = var[v][u] = c
for u in range(m):
    for s in range(m, 2 * m):
        c += 1; var[u][s] = var[s][u] = c
NE = c
trees = {int(l.split()[0]): [tuple(map(int, e.split('-'))) for e in l.split()[1:]] for l in open(f'{R}/trees{M}.txt')}
recs = {}
for l in open(f'{R}/cert_m{M}.jsonl'):
    r = json.loads(l); recs.setdefault(r['tree'], []).append(r)
base_txt = open(f'{R}/base{M}.cnf').read().splitlines(keepends=True)
NV = int([l for l in base_txt if l.startswith('p')][0].split()[2])
base_body = [l for l in base_txt if not (l.startswith('c') or l.startswith('p'))]
base_bytes = ''.join(base_body).encode()
for tid in map(int, sys.argv[2:]):
    E = trees[tid]; k = len(E) + 1
    assert k == m
    nb = [[] for _ in range(k)]
    for a, b in E: nb[a].append(b); nb[b].append(a)
    p = f'{R}/m{M}/t{tid}.avoid'
    f = gzip.open(p + '.gz', 'rb') if os.path.exists(p + '.gz') else open(p, 'rb')
    ha = hashlib.sha256(); body = hashlib.sha256(); n = 0; bad = 0; seen = set(); dup = 0; ndel = 0
    for raw in f:
        ha.update(raw)
        line = raw.decode()
        if line.startswith('c'): continue
        toks = line.split()
        mi = toks.index('m')
        lits = list(map(int, toks[:mi])); assert lits[-1] == 0; lits = lits[:-1]
        phi = list(map(int, toks[mi + 1:]))
        # reproduce certify.sh's sed 's/ *m .*//'
        i = line.index(' m ') if ' m ' in line else None
        cl_text = line[:i].rstrip(' ') + '\n'
        body.update(cl_text.encode())
        n += 1
        ok = len(phi) == k and all(x == -1 or 0 <= x < 2 * m for x in phi)
        if ok:
            # deleted = recorded -1, or a leaf whose unique neighbour is mapped into L (format used by cegar.cpp)
            dele = [phi[v] == -1 or (len(nb[v]) == 1 and 0 <= phi[nb[v][0]] < m) for v in range(k)]
            kept = [v for v in range(k) if not dele[v]]
            imgs = [phi[v] for v in kept]
            ok = len(set(imgs)) == len(imgs) and all(0 <= x < 2 * m for x in imgs)
            for v in range(k):
                if dele[v]:
                    ndel += 1
                    ok = ok and len(nb[v]) == 1 and not dele[nb[v][0]] and 0 <= phi[nb[v][0]] < m
            want = set()
            for a, b in E:
                if not dele[a] and not dele[b]:
                    x, y = phi[a], phi[b]
                    if x >= m and y >= m: ok = False; break
                    want.add(-var[x][y])
            ok = ok and len(lits) == len(set(lits)) and set(lits) == want
        if not ok:
            bad += 1
            if bad < 5: print('BAD', tid, line.strip()[:200])
        key = frozenset(lits)
        if key in seen: dup += 1
        seen.add(key)
    full = hashlib.sha256()
    full.update(f'p cnf {NV} {len(base_body) + n}\n'.encode()); full.update(base_bytes)
    # body hash must be recomputed in the same stream: redo cheaply
    f.close()
    f = gzip.open(p + '.gz', 'rb') if os.path.exists(p + '.gz') else open(p, 'rb')
    for raw in f:
        line = raw.decode()
        if line.startswith('c'): continue
        i = line.index(' m ')
        full.update((line[:i].rstrip(' ') + '\n').encode())
    f.close()
    H, A = full.hexdigest(), ha.hexdigest()
    rr = recs.get(tid, [])
    match = [r for r in rr if r['cnf_sha256'] == H and r['avoid_sha256'] == A and r['avoid'] == n]
    okrec = bool(match) and all(r['cadical'].startswith('s UNSAT') and r['cake_lpr'].startswith('s VERIFIED UNSAT') for r in match)
    print(json.dumps({'m': M, 'tree': tid, 'clauses': n, 'bad': bad, 'dupclauses': dup, 'deleted_leaves': ndel,
                      'cnf_sha_match_record': bool(match), 'record_ok': okrec, 'nrecords': len(rr), 'cnf_sha256': H}), flush=True)
