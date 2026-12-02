#!/usr/bin/env python3
"""Parallel direct 2-planarity tests of the alpha<=2 candidates with induced-obstruction learning.
Worker w of W handles candidates i = w (mod W).  For each candidate G (complement of T):
  1. if some induced subgraph G[S] is isomorphic to a recorded obstruction (a graph already
     shown non-2-planar), G is not 2-planar: record 'eliminated';
  2. otherwise decide with audit/kp_edgeins.py.  If not 2-planar, the search's dead prefix D
     (a subgraph with no 2-planar drawing) lives on a vertex set S; G[S] contains D, so G[S]
     is not 2-planar and is appended to the shared obstruction file.
Usage: learn2.py T.g6 outdir w W [time_limit]   (resumable; shared obstructions.jsonl)"""
import sys, os, json, time, itertools
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base + '/audit')
import networkx as nx
from kp_edgeins import decide
Tfile, outdir, w, W = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
tl = float(sys.argv[5]) if len(sys.argv) > 5 else 1800
os.makedirs(outdir, exist_ok=True)
obsf, logf = outdir + '/obstructions.jsonl', outdir + f'/worker{w}.jsonl'
T = [l.strip() for l in open(Tfile) if l.strip()]
done = set()
if os.path.exists(logf):
    done = set(json.loads(l)['idx'] for l in open(logf) if l.strip())
obs = {}   # (n, m, wlhash) -> list of graphs
nread = 0
def refresh():
    global nread
    if not os.path.exists(obsf): return
    L = open(obsf).read().splitlines()
    for l in L[nread:]:
        if not l.strip(): continue
        r = json.loads(l); H = nx.from_graph6_bytes(r['g6'].encode())
        key = (H.number_of_nodes(), H.number_of_edges(), nx.weisfeiler_lehman_graph_hash(H))
        obs.setdefault(key, []).append((H, r['g6']))
    nread = len(L)
def find_obstruction(G):
    sizes = sorted(set((k[0], k[1]) for k in obs))
    for (s, m) in sizes:
        for S in itertools.combinations(G.nodes(), s):
            H = G.subgraph(S)
            if H.number_of_edges() != m: continue
            key = (s, m, nx.weisfeiler_lehman_graph_hash(H))
            for (O, g6) in obs.get(key, []):
                if nx.is_isomorphic(H, O): return g6
    return None
def log(rec):
    with open(logf, 'a') as f: f.write(json.dumps(rec) + '\n')
for i in range(w, len(T), W):
    if i in done: continue
    refresh()
    G = nx.complement(nx.from_graph6_bytes(T[i].encode()))
    t = time.time()
    hit = find_obstruction(G)
    if hit:
        log({'idx': i, 'result': False, 'by': 'obstruction', 'obstruction': hit, 'time_s': round(time.time() - t, 1)}); continue
    r = decide(G.number_of_nodes(), list(G.edges()), k=2, mode='simple', time_limit=tl, verbose=False)
    rec = {'idx': i, 'T': T[i], 'result': r['result'], 'by': 'search', 'time_s': round(time.time() - t, 1)}
    if r['result'] is False:
        S = sorted(set(x for e in r['dead_prefix_edges'] for x in e))
        H = nx.convert_node_labels_to_integers(G.subgraph(S))
        g6 = nx.to_graph6_bytes(H, header=False).decode().strip()
        rec['obstruction'] = g6; rec['dead_n'] = len(S); rec['dead_m'] = r['dead_prefix_m']
        with open(obsf, 'a') as f: f.write(json.dumps({'g6': g6, 'from': i, 'n': len(S), 'm': H.number_of_edges()}) + '\n')
    elif r['result']:
        rec['verify'] = r.get('verify')
    log(rec)
log({'idx': -1 - w, 'done': True})
