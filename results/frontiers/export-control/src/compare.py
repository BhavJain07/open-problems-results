"""Cross-language comparison of numeric facts, CAS numbers and control-code references.

For every aligned unit (positional path) the multiset of facts in each language is compared
with the majority multiset over the 24 languages. Languages whose structure for an entry
differs from EN are compared at entry level (all units of the entry pooled).

Usage: python3 -I compare.py SRC_DIR 'work/cons_%s.jsonl' OUT.jsonl
"""
import sys, json, collections
sys.path.insert(0, sys.argv[1])
from facts import facts

LANGS = "BG ES CS DA DE ET EL EN FR GA HR IT LV LT HU MT NL PL PT RO SK SL FI SV".split()
pre, outp = sys.argv[2], sys.argv[3]

data = {}
for L in LANGS:
    d = collections.OrderedDict()
    for line in open(pre % L, encoding="utf-8"):
        u = json.loads(line)
        d[u["pos"]] = u
    data[L] = d

EN = data["EN"]
# structure per entry
def entry_struct(L, e):
    return tuple(p for p, u in data[L].items() if u["entry"] == e)

entries = list(dict.fromkeys(u["entry"] for u in EN.values()))
restructured = collections.defaultdict(set)
for e in entries:
    s_en = entry_struct("EN", e)
    for L in LANGS:
        if entry_struct(L, e) != s_en:
            restructured[e].add(L)


def fx(u):
    f = facts(u["text"])
    nums = collections.Counter(str(v) for v, neg, unit, a, b in f["nums"])
    sneg = collections.Counter(str(v) for v, neg, unit, a, b in f["nums"] if neg)
    return {"num": nums, "neg": sneg, "cas": collections.Counter(f["cas"]),
            "ref": collections.Counter(f["refs"])}


cache = {}
for L in LANGS:
    for p, u in data[L].items():
        cache[(L, p)] = fx(u)


def pooled(L, e):
    acc = {k: collections.Counter() for k in ("num", "neg", "cas", "ref")}
    for p, u in data[L].items():
        if u["entry"] == e:
            for k in acc:
                acc[k] += cache[(L, p)][k]
    return acc


out = open(outp, "w", encoding="utf-8")
ncand = collections.Counter()


def compare(key, per):
    """per: {L: facts dict}. Emit candidates against the majority multiset."""
    for kind in ("num", "neg", "cas", "ref"):
        keys = set()
        for L in per:
            keys |= set(per[L][kind])
        for v in keys:
            counts = collections.Counter(per[L][kind][v] for L in per)
            maj, mc = counts.most_common(1)[0]
            if mc == len(per):
                continue
            for L in per:
                c = per[L][kind][v]
                if c != maj:
                    rec = {"key": key, "lang": L, "kind": kind, "value": v, "count": c, "majority": maj,
                           "agree": mc, "n": len(per)}
                    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    ncand[kind] += 1


for e in entries:
    rs = restructured.get(e, set())
    units = [p for p, u in EN.items() if u["entry"] == e]
    for p in units:
        per = {L: cache[(L, p)] for L in LANGS if L not in rs}
        compare(p, per)
    if rs:
        per = {L: pooled(L, e) for L in LANGS}
        # pooled comparison only reports the restructured languages
        for kind in ("num", "neg", "cas", "ref"):
            keys = set()
            for L in per:
                keys |= set(per[L][kind])
            for v in keys:
                counts = collections.Counter(per[L][kind][v] for L in per)
                maj, mc = counts.most_common(1)[0]
                for L in rs:
                    c = per[L][kind][v]
                    if c != maj:
                        out.write(json.dumps({"key": e + "/*", "lang": L, "kind": kind, "value": v, "count": c,
                                              "majority": maj, "agree": mc, "n": 24}, ensure_ascii=False) + "\n")
                        ncand[kind] += 1
out.close()
print("restructured entries:", {e: sorted(v) for e, v in restructured.items()}, file=sys.stderr)
print("candidates:", dict(ncand), file=sys.stderr)
