"""Comparator-direction check across languages, without hand-written lexicons for the 23
non-English languages.

1. In EN, classify the comparator attached to each number occurrence with rules
   (GT, GE, LT, LE; RANGE and NONE are ignored).
2. For every other language, align occurrences by (unit, value) when the value occurs exactly
   once in both EN and L, and collect the L context (up to 5 words before the number, the unit
   and up to 4 words after it).
3. Learn, per language, which context features (word n-grams at a relative side) predict each
   EN class: a feature is kept if it occurs >= MINC times with purity >= PUR.
4. For each aligned occurrence, the L class predicted by its kept features (majority vote,
   weighted by support) is compared with the EN class. Disagreements are candidates; the
   strongest are those where all kept features vote for a single class opposite in direction
   (GT/GE vs LT/LE) or differ in strictness (GT vs GE, LT vs LE).

Usage: python3 -I comparators.py SRCDIR 'work/TAG_%s.jsonl' OUT.tsv
"""
import sys, json, re, collections
sys.path.insert(0, sys.argv[1])
from facts import facts

LANGS = "BG ES CS DA DE ET EL FR GA HR IT LV LT HU MT NL PL PT RO SK SL FI SV".split()
pre, outp = sys.argv[2], sys.argv[3]
MINC, PUR = 6, 0.9

PAREN = re.compile(r"\((?:better|worse|higher|lower|faster|slower|smaller|larger|greater|less|finer|wider|narrower|shorter|longer)\)\s*")

PREFIX = [
    ("GE", r"(equal to or (greater|more|higher|larger|longer|wider|exceeding)( than)?|at least|not less than|no less than|≥|minimum of|a minimum)\s*$"),
    ("LE", r"(equal to or (less|lower|smaller|shorter|fewer|better|narrower|finer)( than)?|not exceeding|not more than|no more than|not greater than|up to( and including)?|≤|maximum of|a maximum|within)\s*$"),
    ("GT", r"(exceeding|more than|greater than|higher than|larger than|longer than|wider than|in excess of|above|over|beyond|>)\s*$"),
    ("LT", r"(less than|lower than|smaller than|shorter than|fewer than|narrower than|below|under|<)\s*$"),
]
POSTFIX = [
    ("GE", r"^\s*(or (more|greater|higher|larger|longer|wider|above|over)|and (above|over|more))\b"),
    ("LE", r"^\s*(or (less|lower|fewer|smaller|shorter|below|narrower|better))\b"),
]
RANGE = re.compile(r"(from|between|range of|range|ranging from)\s*$|^\s*(to|and)\s+[-–]?[0-9]")


def en_class(t, a, b, unit_end):
    before = PAREN.sub("", t[max(0, a - 60):a]).lower()
    before = re.sub(r"[-–]\s*$", "", before).rstrip()
    after = t[unit_end:unit_end + 40].lower()
    if RANGE.search(before) or RANGE.search(t[b:b + 20].lower()):
        return "RANGE"
    for cls, pat in POSTFIX:
        if re.search(pat, after):
            return cls
    for cls, pat in PREFIX:
        if re.search(pat, before):
            return cls
    return "NONE"


WORD = re.compile(r"[^\W\d_]+", re.UNICODE)


def feats(t, a, unit_end):
    bw = WORD.findall(t[max(0, a - 70):a].lower())[-5:]
    aw = WORD.findall(t[unit_end:unit_end + 50].lower())[:4]
    f = set()
    for i in range(len(bw)):
        for j in range(i + 1, min(len(bw), i + 3) + 1):
            f.add("B:" + " ".join(bw[i:j]) + ("$" if j == len(bw) else ""))
    for j in range(1, min(len(aw), 3) + 1):
        f.add("A:" + " ".join(aw[:j]))
    if t[max(0, a - 3):a].strip().endswith(("≥", "≤", ">", "<")):
        f.add("SYM:" + t[max(0, a - 3):a].strip()[-1])
    return f


def occ(text):
    fx = facts(text)
    t = fx["t"]
    out = collections.defaultdict(list)
    for v, neg, unit, a, b in fx["nums"]:
        ue = b + (len(unit) + 1 if unit else 0)
        out[str(v)].append((a, b, ue))
    return t, out


data = {}
for L in ["EN"] + LANGS:
    data[L] = {json.loads(l)["pos"]: json.loads(l)["text"] for l in open(pre % L, encoding="utf-8")}

# EN classes
en_occ = {}
for pos, text in data["EN"].items():
    t, o = occ(text)
    for v, lst in o.items():
        if len(lst) == 1:
            a, b, ue = lst[0]
            c = en_class(t, a, b, ue)
            if c in ("GT", "GE", "LT", "LE"):
                en_occ[(pos, v)] = (c, t[max(0, a - 50):ue + 30])
print("EN classified occurrences:", collections.Counter(c for c, _ in en_occ.values()), file=sys.stderr)

IMM = lambda f: f.endswith("$") or f.startswith("A:") or f.startswith("SYM:")
pred = {}
ctxs = {}
for L in LANGS:
    rows = []
    for (pos, v), (c, enctx) in en_occ.items():
        if pos not in data[L]:
            continue
        t, o = occ(data[L][pos])
        lst = o.get(v, [])
        if len(lst) != 1:
            continue
        a, b, ue = lst[0]
        rows.append((pos, v, c, {f for f in feats(t, a, ue) if IMM(f)}, t[max(0, a - 60):ue + 30]))
    fc = collections.defaultdict(collections.Counter)
    for pos, v, c, F, ctx in rows:
        for f in F:
            fc[f][c] += 1
    kept = {}
    for f, cnt in fc.items():
        n = sum(cnt.values())
        cls, k = cnt.most_common(1)[0]
        if n >= MINC and k / n >= PUR:
            kept[f] = (cls, n)
    for pos, v, c, F, ctx in rows:
        votes = collections.Counter()
        for f in F:
            if f in kept:
                votes[kept[f][0]] += kept[f][1]
        if votes:
            pred[(L, pos, v)] = (votes.most_common(1)[0][0], len(votes) == 1,
                                ";".join(sorted(f for f in F if f in kept)))
            ctxs[(L, pos, v)] = ctx
out = open(outp, "w", encoding="utf-8")
total = collections.Counter()
DIR = {"GT": "up", "GE": "up", "LT": "down", "LE": "down"}
for (pos, v), (c, enctx) in en_occ.items():
    votes = collections.Counter({c: 1})
    dvotes = collections.Counter({DIR[c]: 1})
    for L in LANGS:
        if (L, pos, v) in pred:
            votes[pred[(L, pos, v)][0]] += 1
            dvotes[DIR[pred[(L, pos, v)][0]]] += 1
    n = sum(votes.values())
    if n < 12:
        continue
    cons, k = votes.most_common(1)[0]
    dcons, dk = dvotes.most_common(1)[0]
    for L in ["EN"] + LANGS:
        if L == "EN":
            pc, unan, fs, ctx = c, True, "rule", enctx
        elif (L, pos, v) in pred:
            pc, unan, fs = pred[(L, pos, v)]
            ctx = ctxs[(L, pos, v)]
        else:
            continue
        if not unan:
            continue
        if DIR[pc] != dcons and dk / n >= 0.75:
            kind = "DIRECTION"
        elif pc != cons and k / n >= 0.75:
            kind = "STRICTNESS"
        else:
            continue
        out.write("\t".join([L, pos, v, kind, cons if kind == "STRICTNESS" else dcons, pc,
                              "%d/%d" % (dk if kind == "DIRECTION" else k, n), fs, ctx, enctx]) + "\n")
        total[(L, kind)] += 1
out.close()
print("candidates per language:", dict(total), file=sys.stderr)
