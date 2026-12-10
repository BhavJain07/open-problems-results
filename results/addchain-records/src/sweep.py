"""Run dsa2 over targets, keep the best verified chain per target in ../found/<target>.acc.

usage: python3 sweep.py <iters> <seeds> <jobs> [name-substring ...]
A chain is kept only if chainlib-independent acc_eval reproduces the exponent and the cost.
"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from targets import exponents
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "records_tools"))
from acc_eval import evaluate  # noqa

HERE = os.path.dirname(os.path.abspath(__file__))
FOUND = os.path.join(HERE, "..", "found")
BASE = os.path.join(HERE, "..", "baseline", "log.txt")
os.makedirs(FOUND, exist_ok=True)


def baseline():
    out = {}
    for line in open(BASE):
        m = re.match(r"(\S+) .*cost: (\d+)", line)
        if m:
            out[m.group(1)] = int(m.group(2))
    return out


def current(fn):
    if not os.path.exists(fn):
        return None
    return int(open(fn).readline().split()[1])


def run(job):
    name, e, seed, iters, extra = job
    args = [os.path.join(HERE, "dsa2"), hex(e)[2:], "1", "1", "127", str(iters), str(seed), "4", "0.25", "80"] + extra
    r = subprocess.run(["nice"] + args, capture_output=True, text=True)
    lines = r.stdout.splitlines()
    if not lines or not lines[0].startswith("BEST"):
        return name, None, None
    cost = int(lines[0].split()[1])
    prog = "\n".join(lines[1:]) + "\n"
    v, S, M = evaluate(prog)
    if v != e or S + M != cost:
        print("VERIFY FAIL", name, cost, file=sys.stderr)
        return name, None, None
    return name, cost, lines[0] + "\n" + prog


def main():
    iters, seeds, jobs = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    filt = sys.argv[4:]
    base = baseline()
    work = []
    for name, (_, _, e) in exponents().items():
        if e < 4 or (filt and not any(f in name for f in filt)):
            continue
        for s in range(seeds):
            work.append((name, e, 1000 + s * 7919 + hash(name) % 1000, iters, []))
    with ThreadPoolExecutor(jobs) as ex:
        for name, cost, text in ex.map(run, work):
            if cost is None:
                continue
            fn = os.path.join(FOUND, name.replace("/", "__") + ".acc")
            cur = current(fn)
            if cur is None or cost < cur:
                open(fn, "w").write(text)
                print(f"{name:26s} new {cost}  (addchain {base.get(name)})", flush=True)


if __name__ == "__main__":
    main()
