"""Diagnosis test for the 'dropped minus sign' rows: in every row whose formation
columns are space-separated (the first row after a transition / fugacity line),
choose for each of dfH, dfG, log Kf the sign that matches the nearest normal row
below (dfH, dfG) and the sign forced by dfG (log Kf).  Re-run all checks on the
repaired copy; if the findings in those rows disappear, the diagnosis is confirmed."""
import os, sys, re, glob, shutil
sys.path.insert(0, os.path.dirname(__file__))
import janaf, check
from fractions import Fraction as F

src = os.path.join(check.DATA, "janaf")
dst = os.path.join(check.DATA, "janaf_repaired")
os.makedirs(dst, exist_ok=True)
nrep = 0
for p in sorted(glob.glob(os.path.join(src, "*.txt"))):
    L = open(p, encoding="latin-1").read().splitlines()
    out = []
    for i, l in enumerate(L):
        if re.match(r"^[0-9.]+\t.*[0-9] [ 0-9]", l):
            toks = l.split()
            # find next normal row with 8 tab fields
            nxt = None
            for l2 in L[i + 1:]:
                f2 = l2.split("\t")
                if len(f2) == 8 and " " not in l2:
                    nxt = f2; break
            if nxt is None:
                for l2 in reversed(L[:i]):
                    f2 = l2.split("\t")
                    if len(f2) == 8 and " " not in l2 and janaf.is_num(f2[5]):
                        nxt = f2; break
            fH, fG, lk = toks[5], toks[6], toks[7]
            def sgn_like(tok, ref):
                t = tok.lstrip("-")
                return ("-" + t) if ref.strip().startswith("-") and float(t) != 0 else t
            fH2 = sgn_like(fH, nxt[5])
            fG2 = sgn_like(fG, nxt[6])
            lk2 = lk.lstrip("-")
            if fG2.startswith("-") and float(lk2) != 0:
                lk2 = lk2  # dfG<0 -> logK>0
            elif float(lk2) != 0:
                lk2 = "-" + lk2
            l = "\t".join(toks[:5] + [fH2, fG2, lk2])
            nrep += 1
        out.append(l)
    open(os.path.join(dst, os.path.basename(p)), "w", encoding="latin-1").write("\n".join(out) + "\n")
print("repaired rows:", nrep)

# re-run every check on the repaired copy
import json
rt = janaf.load_all(dst)
for t in rt.values():
    check.check_table(t)
check.check_formation(rt)
for fam, (n, bad) in check.results.items():
    print("repaired", fam, n, len(bad), len({b["table"] for b in bad}))
json.dump({k: {"n": n, "bad": b} for k, (n, b) in check.results.items()},
          open(os.path.join(check.HERE, "..", "results_repaired.json"), "w"), indent=1, default=str)
