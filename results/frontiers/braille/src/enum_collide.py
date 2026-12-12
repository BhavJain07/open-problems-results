"""Exhaustive forward-collision search: every string over ALPHABET of length
1..MAXLEN, pooled with the dictionary word list, liblouis UEB grade 2.
Usage: python enum_collide.py ALPHABET_NAME MAXLEN OUT.json
Stores 64-bit hashes of forward translations in a numpy array, finds
duplicate hashes, then re-translates to confirm exact collisions."""
import sys, os, json, itertools, hashlib, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import lou

ALPHA = {
    "lower": "abcdefghijklmnopqrstuvwxyz",
    "mixed": "abcdefghijklmnopqrstuvwxyz0123456789'-., /()",
    "upper": "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
}
name, maxlen, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
A = ALPHA[name]
words = json.load(open(os.path.join(lou.ROOT, "data/wordlist.json")))

def gen():
    for w in words:
        yield w
    for L in range(1, maxlen + 1):
        for t in itertools.product(A, repeat=L):
            yield "".join(t)

def h(b):
    return int.from_bytes(hashlib.blake2b(b.encode(), digest_size=8).digest(), "little")

N = len(words) + sum(len(A) ** L for L in range(1, maxlen + 1))
H = np.empty(N, dtype=np.uint64)
for i, s in enumerate(gen()):
    H[i] = h(lou.fwd(s))
    if i % 2000000 == 0:
        print(i, N, file=sys.stderr, flush=True)
order = np.argsort(H, kind="stable")
Hs = H[order]
dup = np.nonzero(Hs[1:] == Hs[:-1])[0]
idx = set()
for d in dup:
    idx.add(int(order[d])); idx.add(int(order[d + 1]))
idx = sorted(idx)
# recover strings for the chosen indices
want = set(idx); got = {}
for i, s in enumerate(gen()):
    if i in want:
        got[i] = s
        if len(got) == len(want):
            break
groups = collections.defaultdict(set)
for i in idx:
    s = got[i]; groups[lou.fwd(s)].add(s)
coll = {b: sorted(v) for b, v in groups.items() if len(v) > 1}
json.dump({"alphabet": A, "maxlen": maxlen, "n": N, "version": lou.version(),
           "collisions": coll}, open(out, "w"), ensure_ascii=False, indent=0)
print("strings", N, "collision groups", len(coll), file=sys.stderr)
