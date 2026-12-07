#!/usr/bin/env python3
"""Regenerate the CNF for an UNSAT instance, produce a binary LRAT proof with
CaDiCaL, check it with cake_lpr (verified checker), log the result.
Usage: certify.py rect sx sy k | hexR m k | hexA n k | hexG n M k
Proof files are deleted after a successful check unless --keep (disk budget);
the CNF is deterministic so the check is reproducible."""
import sys, os, subprocess, time, hashlib, json
from solve import W
TOOLS = os.path.join(W, "../five-sages/tools")
kind = sys.argv[1]; args = [int(a) for a in sys.argv[2:] if not a.startswith("--")]
extra = [a for a in sys.argv[2:] if a.startswith("--") and a != "--keep"]
if kind == "rect":
    from rectsat import build; cnf = build(*args)
elif kind == "hexR":
    from hexsat import build_R; cnf, _ = build_R(*args)
elif kind == "hexA":
    from hexsat import build_A; cnf, _ = build_A(*args)
elif kind == "hexG":
    from hexsat import build_G; cnf, _ = build_G(*args)
elif kind == "rectnolex":
    from rectsat import build; cnf = build(*args, lex=False)
name = "%s_%s" % (kind, "_".join(map(str, args)))
cp = "%s/cnf/%s.cnf" % (W, name); pp = "%s/proofs/%s.lrat" % (W, name)
cnf.write(cp, cnf.write_comments)
sha = hashlib.sha256(open(cp, "rb").read()).hexdigest()
t0 = time.time()
r = subprocess.run(["nice", TOOLS + "/cadical", "-q", "--lrat=true", "--binary=true"] + extra + [cp, pp], capture_output=True, text=True)
t1 = time.time()
st = [l for l in r.stdout.splitlines() if l.startswith("s ")]
psize = os.path.getsize(pp) if os.path.exists(pp) else 0
c = subprocess.run(["nice", TOOLS + "/cake_lpr", cp, pp], capture_output=True, text=True)
t2 = time.time()
ok = "s VERIFIED UNSAT" in c.stdout
rec = dict(instance=name, cadical_opts=extra, cnf_sha256=sha, nv=cnf.nv, ncl=len(cnf.clauses), solver=st, solve_sec=round(t1 - t0, 2),
           proof_bytes=psize, cake_lpr=c.stdout.strip().splitlines()[-1:] if c.stdout else c.stderr[-200:], check_sec=round(t2 - t1, 2), verified=ok)
print(json.dumps(rec), flush=True)
open(W + "/logs/certificates.jsonl", "a").write(json.dumps(rec) + "\n")
if os.path.exists(pp) and (not ok or "--keep" not in sys.argv):
    os.remove(pp)
os.remove(cp)
