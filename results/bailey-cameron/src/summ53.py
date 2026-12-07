import sys
for fn in sys.argv[1:]:
    for blk in open(fn).read().split('### ')[1:]:
        lines = blk.splitlines(); label = lines[0]
        rd = [l for l in lines if l.startswith('read=')]
        Ab = [l for l in lines if l.startswith('A(sumR)')]
        ei = [k for k, l in enumerate(lines) if l.startswith('earliest')]
        if not Ab or not ei:
            print(f"{label:45s} INCOMPLETE"); continue
        Aopt = [l.split('q52')[0].strip() for l in lines if 'q52conc' in l]
        flags = [l.split('q52conc=')[1] for l in lines if 'q52conc' in l]
        early = [l.strip().rsplit(' sumR', 1)[0] for l in lines[ei[0] + 1:] if 'sumR=' in l]
        ok = any(e in Aopt for e in early)
        print(f"{label:45s} {rd[0] if rd else '':35s} A={Ab[0].split('best=')[1].split()[0]:>14s} earliest-is-A-opt={ok} q52={'ok' if all(f.startswith('ok') and 'dist=ok' in f for f in flags) else flags}")
