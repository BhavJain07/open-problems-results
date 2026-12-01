#!/usr/bin/env python3
"""Build one case, solve with cadical (or kissat), decode and verify any model independently."""
import sys, os, subprocess, argparse, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen
from check import check677, check255

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')

def solve(E, cnf, solver='cadical', timeout=None, proof=None):
    gen.write_cnf(E, cnf)
    cmd = [os.path.join(TOOLS, solver), cnf]
    if solver == 'cadical':
        cmd += ['-q']
        if proof: cmd += [proof]
        else: cmd += ['--no-binary']
    else:
        cmd += ['-q']
        if proof: cmd += [proof, '--no-binary']
    if timeout:
        cmd = ['timeout', str(timeout)] + cmd
    t = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    dt = time.time() - t
    status = 'UNKNOWN'
    model = set()
    for line in p.stdout.splitlines():
        if line.startswith('s '):
            status = line[2:].strip()
        elif line.startswith('v '):
            model.update(int(v) for v in line[2:].split() if int(v) > 0)
    return status, model, dt

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('n', type=int)
    ap.add_argument('--sigma', default=None)
    ap.add_argument('--fail', type=int, default=None)
    ap.add_argument('--row0', default=None)
    ap.add_argument('--solver', default='cadical')
    ap.add_argument('--timeout', type=int, default=None)
    ap.add_argument('--cnf', default='/tmp/etp677_case.cnf')
    ap.add_argument('--proof', default=None)
    ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()
    sigma = gen.cycle_perm(a.n, [int(v) for v in a.sigma.split(',')]) if a.sigma else None
    row0 = gen.cycle_perm(a.n, [int(v) for v in a.row0.split(',')]) if a.row0 else None
    t0 = time.time()
    E = gen.build(a.n, sigma, a.fail, row0)
    tb = time.time() - t0
    st, model, dt = solve(E, a.cnf, a.solver, a.timeout, a.proof)
    msg = 'n=%d sigma=%s fail=%s row0=%s vars=%d clauses=%d build=%.1fs solve=%.1fs status=%s' % (
        a.n, a.sigma, a.fail, a.row0, E.nv, len(E.clauses), tb, dt, st)
    if st == 'SATISFIABLE':
        T = gen.decode(E, model)
        ok677 = check677(T)
        f255 = check255(T)
        msg += ' check677=%s fails255_at=%s' % (ok677, f255)
        print('TABLE', T)
        if f255:
            fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results',
                              'COUNTEREXAMPLE_n%d_%d.txt' % (a.n, int(time.time())))
            with open(fn, 'w') as f:
                f.write('\n'.join(' '.join(map(str, r)) for r in T) + '\n')
            msg += ' SAVED ' + fn
    if not a.keep and os.path.exists(a.cnf):
        os.remove(a.cnf)
    print(msg, flush=True)
