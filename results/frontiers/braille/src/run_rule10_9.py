"""Run the Rule 10.9.7-10.9.9 checker over several corpora.
Usage: python run_rule10_9.py OUT.json"""
import sys, os, json, itertools, collections
sys.path.insert(0, os.path.dirname(__file__)); import lou
from rule10_9 import violations
import pycountry

res = {"version": lou.version()}
def run(name, items):
    v = {}
    n = 0
    for p in items:
        n += 1
        b, bad = violations(p)
        if bad:
            v[p] = [b, bad]
    byrule = collections.Counter(r for _, bad in v.values() for r, _ in bad)
    res[name] = {"n": n, "nviol": len(v), "byrule": byrule, "viol": v}
    print(name, n, len(v), dict(byrule), file=sys.stderr, flush=True)

A = "abcdefghijklmnopqrstuvwxyz"
for L in (2, 3, 4):
    run(f"lower{L}", ("".join(t) for t in itertools.product(A, repeat=L)))
    run(f"upper{L}", ("".join(t).upper() for t in itertools.product(A, repeat=L)))
words = json.load(open(os.path.join(lou.ROOT, "data/wordlist.json")))
run("dictionary", (w for w in words if w.isalpha()))
iso = set()
for c in pycountry.countries:
    iso.add(c.alpha_2); iso.add(c.alpha_3)
for c in pycountry.currencies:
    iso.add(c.alpha_3)
for l in pycountry.languages:
    if hasattr(l, "alpha_2"): iso.add(l.alpha_2.upper())
    iso.add(l.alpha_3.upper())
for s in pycountry.subdivisions:
    iso.add(s.code.split("-")[1])
run("iso_codes", sorted(x for x in iso if x.isalpha()))
json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=0)
