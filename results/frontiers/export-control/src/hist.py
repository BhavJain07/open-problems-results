"""hist.py POS(new) LANGS : show unit in 2026/2288 and the unit with the same EN text in the 2026-09-21 consolidation."""
import sys, json
pos, langs = sys.argv[1], sys.argv[2].split(",")
def load(tag, L):
    return [json.loads(l) for l in open("work/%s_%s.jsonl" % (tag, L), encoding="utf-8")]
newEN = {u["pos"]: u for u in load("r2288", "EN")}
u = newEN[pos]
cands = [v["pos"] for v in load("cons", "EN") if v["entry"] == u["entry"] and v["text"] == u["text"]]
if not cands:
    # fall back on same positional path
    cands = [pos]
    print("(EN text changed between versions; using same path)")
po = cands[0]
for L in langs:
    n = {v["pos"]: v["text"] for v in load("r2288", L)}
    o = {v["pos"]: v["text"] for v in load("cons", L)}
    print("[%s] 2026/2288 %s: %s" % (L, pos, n.get(pos, "-")[:int(sys.argv[3]) if len(sys.argv) > 3 else 400]))
    print("[%s] cons-2026-09-21 %s: %s\n" % (L, po, o.get(po, "-")[:int(sys.argv[3]) if len(sys.argv) > 3 else 400]))
