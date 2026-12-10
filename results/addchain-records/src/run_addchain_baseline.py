import subprocess, sys, os, time
from targets import exponents
BIN = "results/addchain-records/ext/addchain_bin/addchain"
OUT = "results/addchain-records/baseline"
for name, (k, kind, e) in exponents().items():
    fn = os.path.join(OUT, name.replace("/", "__") + ".acc")
    if os.path.exists(fn) or e < 4:
        continue
    t = time.time()
    r = subprocess.run(["nice", BIN, "search", "-p", "2", hex(e)], capture_output=True, text=True)
    open(fn, "w").write(r.stdout)
    print(name, round(time.time() - t, 1), r.stderr.strip().splitlines()[-3:] if r.stderr else "", flush=True)
