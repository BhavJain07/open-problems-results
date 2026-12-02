#!/usr/bin/env python3
"""Apply a table of decided small graphs (canonical graph6 -> 2-planar?) to the alpha<=2
candidates.  A candidate G is eliminated if some induced subgraph listed in its .idx file
(lines "<candidate index> <canonical graph6>") is NOT 2-planar.
Usage: alpha2_filter.py T.g6 decided.jsonl[,more.jsonl] idxfile[,more] out.g6
Writes the surviving candidates (graph6 of T) and prints a summary."""
import sys, json
Tfile, dec, idx, out = sys.argv[1:5]
bad, good, undecided = set(), set(), set()
for f in dec.split(','):
    for l in open(f):
        if not l.strip(): continue
        r = json.loads(l)
        (bad if r['two_planar'] is False else good if r['two_planar'] else undecided).add(r['g6'])
T = [l.strip() for l in open(Tfile) if l.strip()]
dead = set()
missing = set()
for f in idx.split(','):
    for l in open(f):
        i, g = l.split()
        if g in bad: dead.add(int(i))
        elif g not in good: missing.add(g)
surv = [T[i] for i in range(len(T)) if i not in dead]
open(out, 'w').write(''.join(s + '\n' for s in surv))
print(json.dumps({'candidates': len(T), 'eliminated': len(dead), 'survivors': len(surv),
                  'classes_bad': len(bad), 'classes_good': len(good), 'classes_undecided_or_missing': len(undecided | missing)}))
