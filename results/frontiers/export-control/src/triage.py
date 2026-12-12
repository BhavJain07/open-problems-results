"""Group candidates by (unit, language) and rank them.

Tiers:
  A  two-sided numeric: the language lacks a majority value AND has a value the majority lacks
  B  one-sided numeric, value not a small integer (<= 12) (spelled-out numerals are common)
  C  one-sided small integer
  S  sign (negative number) differences
  X  CAS differences
  R  two-sided reference differences (target differs)
Usage: python3 -I triage.py CAND.jsonl OUT.tsv
"""
import sys, json, collections
from fractions import Fraction

C = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
g = collections.defaultdict(lambda: {"miss": [], "extra": [], "agree": 99})
for c in C:
    k = (c["key"], c["lang"], c["kind"])
    d = c["count"] - c["majority"]
    lst = g[k]["extra"] if d > 0 else g[k]["miss"]
    lst += [c["value"]] * abs(d)
    g[k]["agree"] = min(g[k]["agree"], c["agree"])


def small(v):
    try:
        f = Fraction(v)
    except Exception:
        return False
    return f.denominator == 1 and f <= 12


rows = []
for (key, L, kind), v in g.items():
    miss, extra = sorted(v["miss"]), sorted(v["extra"])
    if kind == "num":
        if miss and extra:
            tier = "A"
        elif any(not small(x) for x in miss + extra):
            tier = "B"
        else:
            tier = "C"
    elif kind == "neg":
        tier = "S"
    elif kind == "cas":
        tier = "X"
    else:
        tier = "R" if (miss and extra) else "R1"
    rows.append((tier, key, L, kind, ",".join(miss), ",".join(extra), v["agree"]))
rows.sort()
with open(sys.argv[2], "w", encoding="utf-8") as f:
    for r in rows:
        f.write("\t".join(map(str, r)) + "\n")
print(collections.Counter(r[0] for r in rows), file=sys.stderr)
