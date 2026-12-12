"""refctx.py TRIAGE.tsv TAG : print context for two-sided reference candidates whose targets are not prefix-related."""
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facts import norm, REF_RE, norm_ref
tag = sys.argv[2]
def load(L):
    return {json.loads(l)["pos"]: json.loads(l) for l in open("work/%s_%s.jsonl" % (tag, L), encoding="utf-8")}
cache = {}
def ctx(L, pos, ref):
    if L not in cache: cache[L] = load(L)
    t = norm(cache[L][pos]["text"]) if pos in cache[L] else ""
    for m in REF_RE.finditer(t):
        if norm_ref(m.group(1), m.group(2)) == ref:
            return t[max(0, m.start() - 70): m.end() + 50]
    return "?"
for line in open(sys.argv[1], encoding="utf-8"):
    tier, pos, L, kind, miss, extra, ag = line.rstrip("\n").split("\t")
    if tier != "R": continue
    ms, es = miss.split(","), extra.split(",")
    if any(a.startswith(b) or b.startswith(a) for a in ms for b in es): continue
    print("##", pos, L, "majority:", miss, "| %s:" % L, extra)
    print("   EN:", ctx("EN", pos, ms[0]))
    print("   %s:" % L, ctx(L, pos, es[0]))
