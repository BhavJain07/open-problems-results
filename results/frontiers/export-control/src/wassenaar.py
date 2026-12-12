"""Entry-level numeric comparison: EU Annex I (EN, 2026/2288) vs Wassenaar 2025 list (pdftotext).
For each control code present in both, compare the multisets of numeric values (absolute,
Fractions) and of CAS numbers. Usage: python3 -I wassenaar.py SRCDIR WA.txt work/r2288_EN.jsonl OUT.tsv"""
import sys, re, json, collections
sys.path.insert(0, sys.argv[1])
from facts import facts
wa = open(sys.argv[2], encoding="utf-8").read()
wa = wa.replace("\f", "\n")
wa = "\n".join(l for l in wa.split("\n") if not re.match(r"\s*(WA-LIST|Cat(egory)?\s*[0-9].*page|[0-9]+\s*$|-\s*[0-9]+\s*-|[0-9]{1,2} (Dec|December) 20[0-9]{2})", l))
wa = re.sub(r"(?<=[0-9]),(?=[0-9]{3}(?![0-9]))", " ", wa)
wa = re.sub(r"(?<=[0-9])\.(?=[0-9])", ",", wa)
wa = re.sub(r"(?m)^\s*([0-9])\.\s?([A-E])\.\s?([0-9]{1,3})\.\s*\n(\s*\n)?",
            lambda m: "%s%s%03d " % (m.group(1), m.group(2), int(m.group(3))), wa)
wa = re.sub(r"(?<![0-9.])([0-9])\.([A-Ea-e])\.([0-9]{1,3})(?=[.\s,;:)])(\.?)",
            lambda m: "%s%s%03d%s" % (m.group(1), m.group(2).upper(), int(m.group(3)), m.group(4)), wa)
wa = wa.split("Sensitive List")[0] if False else wa
# sup-scripts are lost in pdftotext: "10 6" style; rewrite "x 10-6"/"x 10 6"? keep raw, report.
HEAD = re.compile(r"^\s*([0-9][A-E][0-9]{3})\s{1,}(?=\S)", re.M)
pos = [(m.start(), m.group(1)) for m in HEAD.finditer(wa)]
wa_ent = collections.defaultdict(str)
seen = set()
for i, (s, code) in enumerate(pos):
    e = pos[i + 1][0] if i + 1 < len(pos) else len(wa)
    # only the first block that starts an entry (skip in-text references at line start, e.g. notes)
    wa_ent[code] += " " + wa[s:e]
eu_ent = collections.defaultdict(str)
for l in open(sys.argv[3], encoding="utf-8"):
    u = json.loads(l)
    eu_ent[u["entry"]] += " " + u["text"]
def ms(t):
    f = facts(t)
    return collections.Counter(str(v) for v, n, un, a, b in f["nums"]), collections.Counter(f["cas"])
out = open(sys.argv[4], "w", encoding="utf-8")
both = sorted(set(wa_ent) & set(eu_ent))
print("WA entries", len(wa_ent), "EU entries", len([k for k in eu_ent if re.match(r"[0-9][A-E][0-9]{3}$", k)]), "common", len(both), file=sys.stderr)
print("EU-only:", sorted(k for k in eu_ent if re.match(r"[0-9][A-E][0-9]{3}$", k) and k not in wa_ent)[:400], file=sys.stderr)
print("WA-only:", sorted(set(wa_ent) - set(eu_ent)), file=sys.stderr)
n = 0
for k in both:
    a, ca = ms(eu_ent[k]); b, cb = ms(wa_ent[k])
    miss = a - b; extra = b - a
    if miss or extra or ca != cb:
        n += 1
        out.write("\t".join([k, ",".join(sorted(miss.elements())), ",".join(sorted(extra.elements())),
                             ",".join(sorted((ca - cb).elements())), ",".join(sorted((cb - ca).elements()))]) + "\n")
print("entries with numeric differences:", n, file=sys.stderr)
