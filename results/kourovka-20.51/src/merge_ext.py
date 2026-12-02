"""Merge/compare the chunked outputs in results/ext2 (and the 0..1e10 base runs).
For each chunk: cover2 (MR) and check2 (BPSW) outputs must be byte-identical apart from nothing
(same summary line incl. hash and same histogram).  Reports the contiguous verified range,
total primes, overall max least n, and aggregated histogram, for mode main and mode p7."""
import glob, os, re, sys, collections
D = "results/ext2"
def parse(fn):
    L = open(fn).read().splitlines()
    head = L[0]
    m = re.match(r"range \[(\d+),(\d+)\) (.*?): (\d+)\s+maxn=(\d+) at t=(\d+) hash=([0-9a-f]+)", head)
    lo, hi, kind, cnt, maxn, maxt, h = m.groups()
    hist = {int(a.split()[0][2:]): int(a.split()[1]) for a in L[1:] if a.startswith("n=")}
    bad = [a for a in L if a.startswith("NOWITNESS")]
    return dict(lo=int(lo), hi=int(hi), cnt=int(cnt), maxn=int(maxn), maxt=int(maxt), hash=h, hist=hist, bad=bad, text=L)
for mode in ["main", "p7"]:
    chunks = []
    for fn in sorted(glob.glob(f"{D}/cover_{mode}_*.out")):
        cf = fn.replace("cover_", "check_")
        if not os.path.exists(cf): print("unchecked:", fn); continue
        a, b = parse(fn), parse(cf)
        same = a["text"] == b["text"]
        if not same or a["bad"]: print("MISMATCH or NOWITNESS", fn, cf); sys.exit(1)
        chunks.append(a)
    if mode == "main":
        base = [parse(f) for f in ["results/cover_a.out", "results/cover_b.out"]]
        bchk = [parse(f) for f in ["results/check_a.out", "results/check_b.out"]]
        assert all(x["text"] == y["text"] for x, y in zip(base, bchk))
        chunks = base + chunks
    chunks.sort(key=lambda c: c["lo"])
    hi = 0; tot = 0; mx = (0, 0); hist = collections.Counter()
    for c in chunks:
        if c["lo"] != hi: break
        hi = c["hi"]; tot += c["cnt"]; hist.update(c["hist"])
        if c["maxn"] > mx[0]: mx = (c["maxn"], c["maxt"])
    if not chunks: continue
    print(f"[{mode}] contiguous verified range [0,{hi:.4g}) = [0,{hi}); primes>=5: {tot}; max least n = {mx[0]} at t = {mx[1]}; chunks = {len(chunks)}")
    s = sum(hist.values()); c3 = hist.get(3, 0); c15 = sum(v for k, v in hist.items() if k <= 15)
    print(f"   n=3 share {c3/s:.4f}; n<=15 share {c15/s:.4f}")
