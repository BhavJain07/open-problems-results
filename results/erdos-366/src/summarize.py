"""Summarise results/main/progress.log.

* Checks that the completed ranges are contiguous from 0, and reports the verified bound.
* Compares the cumulative 3-full counts at every power of 10 with OEIS A362973
  (the number of cubefull numbers <= 10^n, computed independently).
* Re-verifies every hit by complete factorisation (sympy), classifies it for #366, #366.weaker,
  #364 and #137 (k = 3), and checks the neighbouring windows."""
import re, sys
from sympy import factorint

A362973 = [1, 2, 7, 20, 51, 129, 307, 713, 1645, 3721, 8348, 18589, 41136, 90619, 198767,
           434572, 947753, 2062437, 4480253, 9718457, 21055958, 45575049, 98566055,
           213028539, 460160083, 993533517, 2144335391, 4626664451, 9980028172, 21523027285,
           46408635232, 100053270534]

base = sys.argv[1] if len(sys.argv) > 1 else "results/main"
ranges = {}
for line in open(f"{base}/progress.log"):
    m = re.match(r"RANGE (\d+) (\d+) .*count3full=(\d+) tests=(\d+) hits=(\d+).*secs=([\d.]+)", line)
    if m:
        L, R, c, t, h, s = m.groups()
        ranges[int(L)] = (int(R), int(c), int(t), int(h), float(s))
cur, cum, tests, secs = 0, 0, 0, 0.0
rows = []
while cur in ranges:
    R, c, t, h, s = ranges[cur]
    cum += c; tests += t; secs += s
    k = len(str(R)) - 1
    if R == 10 ** k:
        ok = (k < len(A362973) and A362973[k] == cum)
        rows.append((k, cum, A362973[k] if k < len(A362973) else None, ok))
    cur = R
print(f"verified contiguous range: (0, {cur}]  (~10^{len(str(cur))-1}; {cur:.3e})")
print(f"3-full m enumerated: {cum}; neighbour tests: {tests}; CPU-wall secs (sum of range walls): {secs:.0f}")
print("cumulative 3-full counts at 10^k vs OEIS A362973:")
for k, c, ref, ok in rows:
    print(f"  10^{k:2d}: {c:>14d}  A362973: {ref}  {'OK' if ok else 'MISMATCH'}")
assert all(r[3] for r in rows), "count mismatch!"

def full(x, k):
    return x >= 1 and all(e >= k for e in factorint(x).values())

print("hits (m 3-full, m+d powerful):")
seen = set()
for line in open(f"{base}/hits.txt"):
    m_, d_ = line.split()[:2]
    m, d = int(m_), int(d_)
    if (m, d) in seen: continue
    seen.add((m, d))
    x = m + d
    assert full(m, 3) and full(x, 2), "hit fails re-verification"
    lo, hi = min(m, x), max(m, x)
    tags = []
    if d == -1: tags.append("#366 (powerful n, 3-full n+1)  <-- SOLVES #366")
    else: tags.append("reverse orientation (3-full n, powerful n+1)")
    if full(x, 3): tags.append("consecutive 3-full pair (#366.weaker)")
    if full(lo - 1, 2) or full(hi + 1, 2): tags.append("three consecutive powerful (#364)")
    for n in (lo - 2, lo - 1, lo):   # products n+1, n+2, n+3 containing the pair
        if n >= 0 and full((n + 1) * (n + 2) * (n + 3), 2): tags.append(f"#137 k=3 at n={n}")
    print(f"  m={m} d={d:+d}  m={factorint(m)}  m+d={factorint(x)}  ::  " + "; ".join(tags))
