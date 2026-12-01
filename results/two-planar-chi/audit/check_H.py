# Verify for each tested H: chi(H) = 8-a, H is (8-a)-edge-critical, H has no K_{8-a}-e subgraph, |E(K_a v H)|.
import sys, json, itertools; sys.path.insert(0,'.')
from kp_edgeins import g6_decode, complement
from pysat.solvers import Solver
def colourable(n, E, k):
    S = Solver(name='cadical195'); v = lambda x,c: x*k+c+1
    for x in range(n): S.add_clause([v(x,c) for c in range(k)])
    for (a,b) in E:
        for c in range(k): S.add_clause([-v(a,c), -v(b,c)])
    r = S.solve(); S.delete(); return r
def has_Kt_minus_e(n, E, t):
    adj = [set() for _ in range(n)]
    for a,b in E: adj[a].add(b); adj[b].add(a)
    for S in itertools.combinations(range(n), t):
        miss = sum(1 for a,b in itertools.combinations(S,2) if b not in adj[a])
        if miss <= 1: return True
    return False
R='../results/'
items=[]
for t in json.load(open(R+'join_a3_h9.json'))['tested_2planar']: items.append((3, *g6_decode(t['H'])))
for t in json.load(open(R+'join_a2_h11.json'))['tested_2planar']: items.append((2, *g6_decode(t['H'])))
Ts=json.load(open(R+'join_a1_h13.json'))['edge_critical_T_graph6']
for T in Ts:
    h, ET = g6_decode(T); items.append((1, h, complement(h, ET)))
import networkx as nx
ok=True; canon=set()
for a,h,E in items:
    k = 8-a
    chi_ok = (not colourable(h,E,k-1)) and colourable(h,E,k)
    crit = all(colourable(h,[e for e in E if e!=f],k-1) for f in E)
    kme = has_Kt_minus_e(h,E,k)
    G = nx.Graph(E); compl_conn = nx.is_connected(nx.complement(G))
    mG = a*(a-1)//2 + a*h + len(E)
    good = chi_ok and crit and not kme
    ok &= good
    canon.add((a, nx.weisfeiler_lehman_graph_hash(G)))
    print(a, h, len(E), 'chi=k', chi_ok, 'edge-critical', crit, 'contains K_k-e', kme, 'complement connected', compl_conn, 'e(G)', mG)
print('ALL OK', ok, 'distinct WL hashes', len(canon), 'of', len(items))
