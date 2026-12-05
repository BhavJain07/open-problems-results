#!/usr/bin/env python3
"""Sum the per-part logs of the (5,3) order-8 run and compare with the exact formula.
usage: python3 -I scripts/sum_parts.py logs/ord8_a5s3_full_p*_8.txt"""
import re, sys
FORMULA = {"anti": 1768123367, "iso": 3534704355, "sd": 1542379}
tot = dict(classes=0, sd=0, split=0, splitsd=0, vrec=0, vsd=0, vsplit=0, vsplitsd=0, cpu=0.0, bad=0, parts=0)
for fn in sys.argv[1:]:
    t = open(fn).read()
    g = re.search(r"classes=(\d+) selfdual=(\d+) split=(\d+) split_selfdual=(\d+)", t)
    v = re.search(r"records=(\d+) checked=(\d+) \| non-canonical=(\d+) bad-table=(\d+) .*?selfdual=(\d+) split=(\d+) split_selfdual=(\d+).*?(OK|FAIL)", t)
    c = re.search(r"cpu=([\d.]+)s", t)
    if not (g and v and c): print("incomplete:", fn); tot["bad"] += 1; continue
    tot["parts"] += 1
    for k, x in zip(["classes", "sd", "split", "splitsd"], g.groups()): tot[k] += int(x)
    tot["vrec"] += int(v.group(1)); tot["vsd"] += int(v.group(5)); tot["vsplit"] += int(v.group(6)); tot["vsplitsd"] += int(v.group(7))
    if v.group(1) != v.group(2) or int(v.group(3)) or int(v.group(4)) or v.group(8) != "OK": tot["bad"] += 1
    tot["cpu"] += float(c.group(1))
iso = 2 * tot["classes"] - tot["sd"]
print(f"parts={tot['parts']} generator: anti-classes={tot['classes']} selfdual={tot['sd']} iso={iso} "
      f"split(anti)={tot['split']} split(iso)={2*tot['split']-tot['splitsd']} gen-cpu={tot['cpu']:.0f}s")
print(f"verifier: records={tot['vrec']} selfdual={tot['vsd']} split={tot['vsplit']} split_selfdual={tot['vsplitsd']} failing parts={tot['bad']}")
ok = (tot["classes"] == FORMULA["anti"] and iso == FORMULA["iso"] and tot["sd"] == FORMULA["sd"] and tot["vrec"] == tot["classes"]
      and tot["vsd"] == tot["sd"] and tot["vsplit"] == tot["split"] and tot["vsplitsd"] == tot["splitsd"] and not tot["bad"])
print("formula: anti=%d iso=%d selfdual=%d  ->  %s" % (FORMULA["anti"], FORMULA["iso"], FORMULA["sd"], "ALL MATCH" if ok else "MISMATCH"))
