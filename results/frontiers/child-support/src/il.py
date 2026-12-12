"""Illinois 750 ILCS 5/505 + HFS 2026 conversion table and schedule (Venohr 2026 addendum).
python3 -I il.py dl/il/2026addendumbosnit.txt dl/il/2026grosstonetincome.txt"""
import sys, re
from fractions import Fraction as F
def brackets(path, ncols):
    out = []
    for l in open(path).read().splitlines():
        m = re.match(r'^\s*([\d,]+\.\d\d)\s+-?\s*([\d,]+\.\d\d)((?:\s+\d+){%d})\s*(Commented.*)?$' % ncols, l)
        if m:
            out.append((F(m.group(1).replace(',','')), F(m.group(2).replace(',','')), list(map(int, m.group(3).split()))))
    return out
add = open(sys.argv[1]).read()
i = add.find('PPENDIX B')
open('/tmp/il_sched.txt','w').write(add[i:])
S = brackets('/tmp/il_sched.txt', 6)
C = brackets(sys.argv[2], 2)
for name, T in (("schedule", S), ("conversion", C)):
    gaps = [(a[1], b[0]) for a, b in zip(T, T[1:]) if b[0] - a[1] != F(1,100)]
    nm = [(a[0], b[0], j) for a, b in zip(T, T[1:]) for j in range(len(a[2])) if b[2][j] < a[2][j]]
    print(name, "rows", len(T), "range", float(T[0][0]), float(T[-1][1]), "gaps/overlaps:", gaps[:10], "non-monotone:", nm[:10])
print("schedule children non-monotone:", [(r[0], j) for r in S for j in range(5) if r[2][j+1] < r[2][j]])
def look(T, x):
    for lo, hi, v in T:
        if lo <= x <= hi: return v
    return None
FPG = F(15960)
for label, frac in (("2026 law (75% FPG)", F(3,4)), ("P.A. 104-733 eff. 1-1-2027 (100% FPG)", F(1))):
    thr = FPG*frac/12
    a, b = thr, thr + F(1,100)
    net = look(C, b)[1]                        # obligor: parent without majority of parenting time
    sch = look(S, F(net))
    print(f"{label}: threshold gross {float(thr):.2f}/mo; at {float(a):.2f}: $40/child (max $120);"
          f" at {float(b):.2f}: net {net}, sole-income schedule amounts k=1..6 {sch}")
    for k in (1, 2, 3):
        print(f"   k={k}: monthly obligation {min(40*k,120)} -> {sch[k-1]}  (jump {sch[k-1]-min(40*k,120)})")
