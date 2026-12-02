#!/usr/bin/env python3
"""Decide 2-planarity of small graphs (graph6, one per line, first column may be a count) with
one of the two exhaustive enumerators.  Usage: classify_sub.py infile outfile.jsonl [tool] [tl]
tool = 'edgeins' (audit/kp_edgeins.py, edge insertion) or 'drawenum' (scripts/draw_enum.py)."""
import sys, json, os, time
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base + '/audit'); sys.path.insert(0, base + '/scripts')
import networkx as nx
inp, outp = sys.argv[1], sys.argv[2]
tool = sys.argv[3] if len(sys.argv) > 3 else 'edgeins'
tl = float(sys.argv[4]) if len(sys.argv) > 4 else 900
done = set()
if os.path.exists(outp):
    done = set(json.loads(l)['g6'] for l in open(outp) if l.strip())
for line in open(inp):
    g6 = line.split()[-1]
    if not g6 or g6 in done: continue
    G = nx.from_graph6_bytes(g6.encode()); n = G.number_of_nodes(); E = list(G.edges())
    t = time.time()
    if tool == 'edgeins':
        from kp_edgeins import decide
        r = decide(n, E, k=2, mode='simple', time_limit=tl, verbose=False)['result']
    else:
        from draw_enum import drawings_of
        L, _ = drawings_of(n, E, k=2, first_only=True); r = bool(L)
    rec = {'g6': g6, 'n': n, 'm': len(E), 'tool': tool, 'two_planar': r, 'time_s': round(time.time() - t, 1)}
    with open(outp, 'a') as f: f.write(json.dumps(rec) + '\n')
