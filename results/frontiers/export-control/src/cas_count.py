"""Count distinct CAS numbers in Annex I per language and diff against the union/majority."""
import sys, json, collections
sys.path.insert(0, sys.argv[1])
from facts import facts
LANGS = "BG ES CS DA DE ET EL EN FR GA HR IT LV LT HU MT NL PL PT RO SK SL FI SV".split()
pre = sys.argv[2]
per = {}
occ = {}
for L in LANGS:
    s = collections.Counter(); where = collections.defaultdict(list)
    for line in open(pre % L, encoding="utf-8"):
        u = json.loads(line)
        for c in facts(u["text"])["cas"]:
            s[c] += 1; where[c].append(u["pos"])
    per[L] = s; occ[L] = where
allc = collections.Counter()
for L in LANGS:
    for c in per[L]:
        allc[c] += 1
for L in LANGS:
    print(L, "distinct", len(per[L]), "occurrences", sum(per[L].values()),
          "missing(vs >=12 langs):", sorted(c for c in allc if allc[c] >= 12 and c not in per[L])[:12],
          "unique-ish:", sorted((c, occ[L][c][:2]) for c in per[L] if allc[c] <= 3)[:12])
print("--- malformed / checksum")
from facts import cas_ok
for L in LANGS:
    for line in open(pre % L, encoding="utf-8"):
        u = json.loads(line)
        f = facts(u["text"])
        for c in f["cas"]:
            if not cas_ok(c): print(L, u["pos"], "CHECKSUM FAIL", c)
        for c in f["badcas"]:
            print(L, u["pos"], "MALFORMED", c)
