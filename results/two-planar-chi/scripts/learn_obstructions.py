#!/usr/bin/env python3
"""Obstruction learning for the alpha<=2 candidates (Theorem on independence number 2).
Repeat: take the first remaining candidate G (complement of T), decide 2-planarity with the
edge-insertion enumerator (audit/kp_edgeins.py).  If G is not 2-planar, the search reports a
'dead prefix': a subgraph D of G (the first edges in insertion order) that already has no
2-planar drawing.  Every remaining candidate containing D as a (not necessarily induced)
subgraph is eliminated.  If G IS 2-planar, it is recorded (this would be an 8-chromatic
2-planar graph, since alpha(G) <= 2 and n = 15).
Usage: learn_obstructions.py T.g6 out_dir [time_limit]   (resumable)"""
import sys, os, json, time
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base + '/audit')
import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher
from kp_edgeins import decide
Tfile, outdir = sys.argv[1], sys.argv[2]
tl = float(sys.argv[3]) if len(sys.argv) > 3 else 1800
os.makedirs(outdir, exist_ok=True)
logf = outdir + '/learn.jsonl'
T = [l.strip() for l in open(Tfile) if l.strip()]
G = [nx.complement(nx.from_graph6_bytes(t.encode())) for t in T]
alive = set(range(len(T)))
obst = []
if os.path.exists(logf):   # resume
    for l in open(logf):
        r = json.loads(l)
        if r['kind'] == 'test' and r['result'] is not False: alive.discard(r['idx'])
        if r['kind'] == 'test' and r['result'] is False:
            D = nx.Graph(); D.add_edges_from(map(tuple, r['dead_prefix_edges'])); obst.append(D)
    for D in obst:
        alive = {i for i in alive if not GraphMatcher(G[i], D).subgraph_is_monomorphic()}
def log(rec):
    with open(logf, 'a') as f: f.write(json.dumps(rec) + '\n')
while alive:
    i = min(alive)
    t = time.time()
    r = decide(G[i].number_of_nodes(), list(G[i].edges()), k=2, mode='simple', time_limit=tl, verbose=False)
    rec = {'kind': 'test', 'idx': i, 'T': T[i], 'result': r['result'], 'time_s': round(time.time() - t, 1)}
    if r['result'] is False:
        rec['dead_prefix_edges'] = r['dead_prefix_edges']; rec['dead_n'] = r['dead_prefix_n']; rec['dead_m'] = r['dead_prefix_m']
        D = nx.Graph(); D.add_edges_from(map(tuple, r['dead_prefix_edges']))
        before = len(alive)
        alive = {j for j in alive if j != i and not GraphMatcher(G[j], D).subgraph_is_monomorphic()}
        rec['eliminated'] = before - len(alive); rec['alive'] = len(alive)
    else:
        alive.discard(i); rec['alive'] = len(alive)
        if r['result']: rec['verify'] = r.get('verify')
    log(rec)
log({'kind': 'done'})
