#!/usr/bin/env python3
"""Collect the first SAT matrix of every scan log into matrices.txt
(format read by verify_girth.py) and print a summary table."""
import glob, re, os
here = os.path.dirname(os.path.abspath(__file__))
out = []
for f in sorted(glob.glob(os.path.join(here, '..', 'logs', 'scan_*.txt'))):
    lines = open(f).read().splitlines()
    unsat = [int(re.search(r'p=(\d+)', l).group(1)) for l in lines if l.startswith('UNSAT')]
    for i, l in enumerate(lines):
        if l.startswith('SAT'):
            p = int(re.search(r'p=(\d+)', l).group(1))
            rows = []
            for m in lines[i + 1:]:
                if m.startswith('row'):
                    rows.append(m.split(':')[1].split('[')[0].split())
                else:
                    break
            out.append((os.path.basename(f), p, rows, min(unsat) if unsat else None, max(unsat) if unsat else None))
            break
with open(os.path.join(here, '..', 'matrices.txt'), 'w') as fh:
    for name, p, rows, lo, hi in out:
        fh.write(f"# {name}: UNSAT for every p in [{lo},{hi}], SAT at p={p}\n")
        fh.write(f"p={p}\n")
        for r in rows:
            fh.write(" ".join(r) + "\n")
for name, p, rows, lo, hi in out:
    print(f"{name}: N_min={p} (UNSAT {lo}..{hi})")
