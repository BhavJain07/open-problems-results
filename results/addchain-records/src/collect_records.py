"""Collect deployed/published chain costs and match them to targets by exponent value.
Sources (local copies in ext/): addchain results page (best-known column), Brian Smith's page
(converted to acc and re-evaluated), gnark-crypto element_exp.go (Operations comments),
blst recip/sqrt headers (selected Bos-Coster line)."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "records_tools"))
from acc_eval import evaluate
from targets import exponents

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
byval = {e: name for name, (_, _, e) in exponents().items()}
rec = {}

def put(e, src, c):
    if e in byval:
        rec.setdefault(byval[e], []).append((src, c))

for f in glob.glob(f"{R}/records_raw/acc/bs/*.acc"):
    v, S, M = evaluate(open(f).read())
    put(v, "briansmith", S + M)
    # BS 'InverseSquared' chains compute p-3 (then x^(p-3)*x... ) - record anyway under p-3 if matched
for f in glob.glob(f"{R}/ext/sources/zk/gnark-crypto/*.go"):
    s = open(f).read()
    for m in re.finditer(r"is equivalent to z\.Exp\(x, ([0-9a-f]+)\)\.(.*?)Operations: (\d+) squares (\d+) multiplies", s, re.S):
        put(int(m.group(1), 16), "gnark-crypto", int(m.group(3)) + int(m.group(4)))
for f in glob.glob(f"{R}/ext/sources/zk/blst/*-addchain.h"):
    s = open(f).read()
    m = re.search(r"Generated with 'addchain (\d+)'", s)
    c = re.search(r":\s+(\d+) \(\s*\d+\) <<<", s)
    if m and c:
        put(int(m.group(1)), "blst", int(c.group(1)))
from nim_chain_eval import run as nimrun
for f in glob.glob(f"{R}/ext/sources/lib2/cst_*.nim"):
    for _, e, S, M in nimrun(f):
        if e:
            put(e, "constantine", S + M)
json.dump(rec, open(f"{R}/records_raw/deployed.json", "w"), indent=1, sort_keys=True)
for k, v in sorted(rec.items()):
    print(k, v)
