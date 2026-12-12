"""verdiff.py OLDTAG NEWTAG OUT : units whose EN text is identical in both versions but whose text in
language L changed. Alignment: (entry, EN text) unique within the entry in both versions."""
import sys, json, collections, difflib
LANGS = "BG ES CS DA DE ET EL FR GA HR IT LV LT HU MT NL PL PT RO SK SL FI SV".split()
old, new, outp = sys.argv[1:4]
def load(tag, L):
    return [json.loads(l) for l in open("work/%s_%s.jsonl" % (tag, L), encoding="utf-8")]
def keymap(units):
    c = collections.Counter((u["entry"], u["text"]) for u in units)
    return {(u["entry"], u["text"]): u["pos"] for u in units if c[(u["entry"], u["text"])] == 1}
eo, en = keymap(load(old, "EN")), keymap(load(new, "EN"))
pairs = [(eo[k], en[k]) for k in eo if k in en]
print("aligned unchanged EN units:", len(pairs), file=sys.stderr)
out = open(outp, "w", encoding="utf-8")
cnt = collections.Counter()
for L in LANGS:
    o = {u["pos"]: u["text"] for u in load(old, L)}
    n = {u["pos"]: u["text"] for u in load(new, L)}
    for po, pn in pairs:
        a, b = o.get(po), n.get(pn)
        if a is None or b is None or a == b:
            continue
        cnt[L] += 1
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        ch = [(a[i1:i2], b[j1:j2]) for tg, i1, i2, j1, j2 in sm.get_opcodes() if tg != "equal"]
        out.write(json.dumps({"lang": L, "old": po, "new": pn, "changes": ch}, ensure_ascii=False) + "\n")
print(dict(cnt), file=sys.stderr)
