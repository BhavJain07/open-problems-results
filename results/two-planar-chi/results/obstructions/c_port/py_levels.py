# helper: run draw_enum.drawings_of with verbose level counts (first_only per argv[2])
import sys, os, time, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../scripts'))
import networkx as nx
from draw_enum import drawings_of
fo = (sys.argv[1] == 'first') if len(sys.argv) > 1 else True
for line in sys.stdin:
    g6 = line.split()[-1] if line.split() else None
    if not g6: continue
    G = nx.from_graph6_bytes(g6.encode()); n = G.number_of_nodes(); E = list(G.edges())
    t = time.time()
    print(g6, file=sys.stderr, flush=True)
    L, order = drawings_of(n, E, k=2, first_only=fo, verbose=True)
    if not fo: print('  last level:', len(L), file=sys.stderr)
    print(json.dumps({'g6': g6, 'n': n, 'm': len(E), 'tool': 'drawenum', 'two_planar': bool(L), 'time_s': round(time.time()-t, 3), 'order': order}), flush=True)
