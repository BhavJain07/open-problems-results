"""Summarise lap opt output: per class, Q5.2 status of A-, D-, E-optimal designs."""
import sys
txt = open(sys.argv[1]).read().split('### ')[1:]
for blk in txt:
    lines = blk.splitlines(); label = lines[0]
    out = []; cur = None
    for l in lines[1:]:
        if l.startswith(('A(', 'D(', 'E(')):
            cur = l.split('(')[0]; cnt = int(l.split('count=')[1]); out.append([cur, cnt, []])
        elif 'q52conc=' in l and cur:
            out[-1][2].append(l.split('q52conc=')[1].split()[0])
    s = []
    for c, cnt, fl in out:
        tag = 'FAIL' if all(f == 'FAIL' for f in fl) else ('some-FAIL' if 'FAIL' in fl else ('TIE' if 'TIE' in fl else 'ok'))
        s.append(f"{c}[{cnt}]:{tag}")
    if any('FAIL' in x or 'TIE' in x for x in s) or '-v' in sys.argv:
        print(f"{label:22s} " + "  ".join(s))
