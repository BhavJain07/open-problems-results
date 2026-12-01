import sys, itertools
sys.path.insert(0, '.')
from bases import *
bases_list = []
for q in [2,3,4,5,7,8,9]: bases_list.append((f'PG2({q})', lambda q=q: pg2_incidence(q)))
for q in [2,3,4,5]: bases_list.append((f'W({q})', lambda q=q: gq_symplectic(q)))
for k in [4,5,6]: bases_list.append((f'O{k}', lambda k=k: odd_graph(k)))
for k in [4,5,6]: bases_list.append((f'2O{k}', lambda k=k: odd_graph(k, True)))
bases_list.append(('HoSi', hoffman_singleton))
maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
for name, fn in bases_list:
    adj = fn(); N = len(adj); d = len(adj[0])
    if any(len(a) != d for a in adj): print(name, 'irregular'); continue
    other = N - 1
    for F in [0, 1]:
        for r in [0, 1, 2]:
            for hubB, hubC, hubK in itertools.product([0, 1], repeat=3):
                if r == 0 and (hubB or hubC or hubK or F == 0): continue
                if r < 2 and hubK: continue
                # fraction of ports must exceed 4/5 (if hubs not Soltes)
                n, E, port, hubs = decorated(adj, F, r, hubB, hubC, hubK)
                if n > maxn: continue
                qs = [port[(0, adj[0][0])], port[(other, adj[other][0])]] + ([hubs[0][0], hubs[other][0]] if r else [])
                W, res = evaluate(n, E, qs)
                frac_ok = d / (d + r) > 0.8
                print(f"{name} d={d} N={N} F={F} r={r} B={hubB} C={hubC} K={hubK} n={n} W={W} dport={res[qs[0]]},{res[qs[1]]} dhub={[res[x] for x in qs[2:]]} {'FRAC_OK' if frac_ok else ''}", flush=True)
