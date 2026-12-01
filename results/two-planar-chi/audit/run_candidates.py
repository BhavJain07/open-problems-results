import sys, json, time; sys.path.insert(0,'.')
from kp_edgeins import *
R = '../results/'
def candidates():
    out = []
    d = json.load(open(R+'join_a3_h9.json'))
    for t in d['tested_2planar']:
        h, E = g6_decode(t['H']); n, GE = join_Ka(3, h, E); out.append(('a3_'+t['H'], n, GE, t['edges_G']))
    d = json.load(open(R+'join_a2_h11.json'))
    for t in d['tested_2planar']:
        h, E = g6_decode(t['H']); n, GE = join_Ka(2, h, E); out.append(('a2_'+t['H'], n, GE, t['edges_G']))
    d = json.load(open(R+'join_a1_h13.json'))
    for T in d['edge_critical_T_graph6']:
        h, ET = g6_decode(T); E = complement(h, ET); n, GE = join_Ka(1, h, E); out.append(('a1_'+T, n, GE, None))
    return out
if __name__ == '__main__':
    part, nparts, tl, outf = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    mode = sys.argv[5] if len(sys.argv) > 5 else 'simple'
    C = candidates()
    done = set()
    try:
        for line in open(outf): done.add(json.loads(line)['name'])
    except FileNotFoundError: pass
    for i, (name, n, GE, eg) in enumerate(C):
        if i % nparts != part or name in done: continue
        assert eg is None or eg == len(GE)
        r = decide(n, GE, k=2, mode=mode, time_limit=tl, verbose=False)
        r.update(name=name, n=n, m=len(GE), mode=mode)
        print(json.dumps(r), flush=True)
        with open(outf, 'a') as f: f.write(json.dumps(r) + '\n')
