#!/usr/bin/env python3
"""Collect the parameter sweep: check that the verified subintervals tile one closed interval [F-, F+] and report
the margins and the return-time range.

usage: check_param.py DIR [--rerun-checks]
  For every DIR/*.in whose .out ends with ALL VERIFIED, read [lo, hi] from line 2 of the .in file.
  --rerun-checks : rerun `cover` with COV_CHECKONLY=1 (disjointness and transversality of the sets only, fast) on
                   every input whose .out predates the transversality check.
"""
import glob, os, re, subprocess, sys
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
d = sys.argv[1]
rerun = "--rerun-checks" in sys.argv
runs = []
for fin in sorted(glob.glob(os.path.join(d, "*.in"))):
    if "_failed" in fin:
        continue
    fout = fin[:-3] + ".out"
    if not os.path.exists(fout):
        continue
    out = open(fout).read()
    if "\nALL VERIFIED" not in "\n" + out or "NOT ALL VERIFIED" in out:   # exact line, not "NOT ALL VERIFIED"
        continue
    par = open(fin).read().split("\n")[1].split()
    lo, hi = Decimal(par[2]), Decimal(par[3])
    if "sets transversal to the section" not in out:
        if not rerun:
            print("note: %s has no transversality line (use --rerun-checks)" % fout)
        else:
            c = subprocess.run([os.path.join(HERE, "cover")], stdin=open(fin), capture_output=True, text=True,
                               env=dict(os.environ, COV_CHECKONLY="1"))
            if "CHECKS OK" not in c.stdout:
                print("CHECK FAILED", fin); sys.exit(1)
            out += "\n[rerun of checks]\n" + c.stdout
            open(fout, "w").write(out)
    rt = re.search(r"return time of G on the union of the N_i: \[([\d.]+), ([\d.]+)\]", out)
    qs = [float(x) for x in re.findall(r"max\|Qs\| there = ([\d.e+-]+)", out)]
    edges = []
    for a, b in re.findall(r"edge \w+: Q0 in \[([-\d.e+]+), ([-\d.e+]+)\]", out):
        a, b = float(a), float(b)
        edges.append(a if a > 0 else -b)
    runs.append((lo, hi, float(rt.group(1)), float(rt.group(2)), max(qs), min(edges), fin))
runs.sort()
ok = True
for r1, r2 in zip(runs, runs[1:]):
    if r1[1] != r2[0]:
        print("GAP between %s and %s" % (r1[1], r2[0])); ok = False
if not runs:
    print("no verified runs"); sys.exit(1)
print("verified subintervals: %d" % len(runs))
print("union: [%s, %s] %s" % (runs[0][0], runs[-1][1], "(contiguous)" if ok else "(NOT contiguous)"))
print("return time of G over all F: [%.6f, %.6f]" % (min(r[2] for r in runs), max(r[3] for r in runs)))
print("max |Qs| over all relations and F: %.6f   (required < 1)" % max(r[4] for r in runs))
print("min edge |Q0| over all relations and F: %.6f   (required > 1)" % min(r[5] for r in runs))
sys.exit(0 if ok else 1)
