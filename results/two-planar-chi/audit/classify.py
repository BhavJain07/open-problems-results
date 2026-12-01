import json, networkx as nx
R=[json.loads(l) for l in open('cand_simple.jsonl')]
classes=[]
for r in R:
    G=nx.Graph([tuple(e) for e in r['dead_prefix_edges']])
    for c in classes:
        if nx.is_isomorphic(c['G'],G): c['members'].append(r['name']); break
    else: classes.append(dict(G=G,members=[r['name']]))
out=[]
for i,c in enumerate(classes):
    G=nx.convert_node_labels_to_integers(c['G'])
    comp=nx.complement(G)
    out.append(dict(cls=i,n=G.number_of_nodes(),m=G.number_of_edges(),complement_edges=sorted(map(sorted,comp.edges())),
                    edges=sorted(map(sorted,G.edges())),members=c['members']))
    print(i,G.number_of_nodes(),G.number_of_edges(),len(c['members']),'complement degseq',sorted(d for _,d in comp.degree()), 'compl edges',comp.number_of_edges())
json.dump(out,open('dead_prefix_classes.json','w'),indent=1)
