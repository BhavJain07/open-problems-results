import json, collections, sys
for m in range(3, 13):
    rows = [json.loads(l) for l in open('cert_m%d.jsonl' % m)]
    trees = {int(l.split()[0]): ' '.join(l.split()[1:]) for l in open('trees%d.txt' % m)}
    try: drows = [json.loads(l) for l in open('drat_m%d.jsonl' % m)]
    except FileNotFoundError: drows = []
    dmap = collections.defaultdict(list)
    for r in drows: dmap[r['tree']].append(r)
    c = collections.Counter(); bad = []
    byt = collections.defaultdict(list)
    for r in rows: byt[r['tree']].append(r)
    for t, rs in byt.items():
        ok_all = False
        for r in rs:
            ok = (r['check_avoid'].startswith('OK ') and 'avoid=%d ' % r['avoid'] in r['check_avoid'] + ' '
                  and r['cadical'].startswith('s UNSATISFIABLE') and r['cake_lpr'].startswith('s VERIFIED UNSAT')
                  and r['edges'] == trees[t])
            dr = 's VERIFIED' in r.get('drat_trim', '') and r.get('kissat', '').startswith('s UNSATISFIABLE')
            dr2 = any(d['cnf_sha256'] == r['cnf_sha256'] and 's VERIFIED' in d['drat_trim'] and d['kissat'].startswith('s UNSAT') for d in dmap[t])
            c['lrat_ok'] += ok; c['drat_in_row'] += dr; c['drat_sep'] += dr2
            if ok and (dr or dr2): ok_all = True
            if not ok: bad.append((t, r['check_avoid'][:40], r['cadical'][:20], r['cake_lpr'][:30]))
        c['trees_fully_ok'] += ok_all
        hs = {r['cnf_sha256'] for r in rs}
        if len(hs) > 1: c['dup_hash_mismatch'] += 1
    print(m, 'trees', len(trees), 'rows', len(rows), dict(c), 'bad', bad[:3], 'not_ok_trees', sorted(set(trees) - {t for t in byt}))
