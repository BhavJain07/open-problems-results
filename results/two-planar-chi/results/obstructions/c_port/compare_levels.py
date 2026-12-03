# compare Python (py_levels.py stdout: verbose lines + json) with C (-v stderr + json stdout)
import sys, json, re, subprocess
def parse_py(path):
    recs, cur = [], []
    for l in open(path):
        if l.startswith('{'):
            r = json.loads(l); r['levels'] = cur; recs.append(r); cur = []
        elif 'after vertex' in l: cur.append(l.strip())
    return recs
def run_c(g6, exe):
    p = subprocess.run([exe, '-v'], input=g6 + '\n', capture_output=True, text=True, check=True)
    return json.loads(p.stdout), [l.strip() for l in p.stderr.splitlines() if 'after vertex' in l]
exe = sys.argv[1]
ok = bad = 0; rows = []
for path in sys.argv[2:]:
    for r in parse_py(path):
        c, lv = run_c(r['g6'], exe)
        same = (c['two_planar'] == r['two_planar']) and (lv == r['levels'])
        ok += same; bad += (not same)
        rows.append((r['g6'], r['n'], r['m'], r['two_planar'], c['two_planar'], lv == r['levels'], len(lv), r['time_s'], c['time_s']))
for x in rows: print(*x, sep='\t')
pt = sum(x[7] for x in rows); ct = sum(x[8] for x in rows)
print(f'match {ok} mismatch {bad}; true {sum(x[3] for x in rows)} false {sum(not x[3] for x in rows)}; py {pt:.1f}s C {ct:.2f}s speedup {pt/ct:.0f}x')
