"""Coverage of Rules 10.9.7-10.9.9 by liblouis: among standing-alone lowercase
letter strings of length L whose braille (without a leading grade 1 indicator)
would carry a spurious shortform reading, how many does liblouis protect with
the indicator?  Usage: python coverage10_9.py OUT.json"""
import sys, os, json, itertools
sys.path.insert(0, os.path.dirname(__file__)); import lou
from rule10_9 import readings

def spurious(p, b):
    low = p.lower(); bad = []
    for rule, r in readings(b):
        if rule == "10.9.7":
            ok = low == r
        elif r.endswith("…") and not r.startswith("…"):
            ok = low.startswith(r[:-1])
        else:
            ok = r.strip("…") in low
        if not ok:
            bad.append((rule, r))
    return bad

res = {}
for L in (2, 3, 4):
    prot, viol = [], []
    for t in itertools.product("abcdefghijklmnopqrstuvwxyz", repeat=L):
        p = "".join(t); b = lou.fwd(p)
        if b.startswith("⠰⠰"):
            if spurious(p, b[2:]): prot.append(p)
        elif b.startswith("⠰"):
            if spurious(p, b[1:]): prot.append(p)
        elif spurious(p, b):
            viol.append(p)
    res[L] = {"protected": prot, "violations": viol}
    print(L, "at risk", len(prot) + len(viol), "protected", len(prot), "violations", len(viol), file=sys.stderr)
json.dump(res, open(sys.argv[1], "w"), indent=0)
