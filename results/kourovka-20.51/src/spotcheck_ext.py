"""Sympy re-check of random stored records (t, n) with n >= 151 from the extension runs
(results/ext2/list_main_*.txt.gz): t prime, n(t-n)+1 prime, and no smaller odd n works."""
import gzip, glob, random
from sympy import isprime
random.seed(7)
tot = bad = 0
for fn in sorted(glob.glob("results/ext2/list_main_*.txt.gz")):
    L = [l for l in gzip.open(fn, "rt").read().split("\n") if l.strip()]
    for l in random.sample(L, min(100, len(L))):
        t, n = map(int, l.split()); tot += 1
        ok = isprime(t) and isprime(n*(t-n)+1) and all(not isprime(m*(t-m)+1) for m in range(3, n, 2))
        bad += not ok
print(f"sampled {tot} records from {len(glob.glob('results/ext2/list_main_*.txt.gz'))} chunks; failures {bad}")
