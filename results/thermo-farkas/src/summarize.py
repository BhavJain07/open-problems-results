"""Write findings.csv (one line per certified infeasible check) with a category label
and the name of the Lean theorem that certifies it (when formalised)."""
import csv, json, os, re
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
res = json.load(open(os.path.join(ROOT, "results.json")))
sel = json.load(open(os.path.join(ROOT, "selected.json")))
rep = json.load(open(os.path.join(ROOT, "results_repaired.json")))
REPKEYS = {(fam, b["table"], b.get("T", b.get("T1", "")), b.get("T2", ""), b.get("side", ""))
           for fam in rep for b in rep[fam]["bad"]}


def tdisp(t):
    t = str(t)
    if "/" in t:
        v = F(t)
        return f"{float(v):.2f}".rstrip("0").rstrip(".")
    return t

# book-verified labels (page images inspected, see RESULT.md)
BOOK_SAME = {"Al-073", "B-116", "Hf-001", "S-016", "N-024", "Cs-005", "H-070", "H-046"}
WEB_DIFFERS = {"B-133", "B-049", "Al-030"}
STALE_REF_EL = {"Cr", "W"}


def glitch(b):
    return any(" " in b.get(k, "") for k in ("line", "line1", "line2", "line298"))


def ident(s):
    return re.sub(r"[^A-Za-z0-9]", "_", s)


def category(fam, b):
    t = b["table"]
    k = (fam, t, b.get("T", b.get("T1", "")), b.get("T2", ""), b.get("side", ""))
    if glitch(b) and fam in ("B", "D1", "D2"):
        return "WEB-SIGN (minus signs dropped in web rendition; book correct)"
    if t in WEB_DIFFERS:
        return "WEB-VERSION (web table differs from printed book; web version inconsistent)"
    if fam in ("D1", "D2"):
        els = set(e for e in b["refs"] if e != "e-")
        if "Cr" in els and t.startswith(("C-", "Cr-")):
            return "STALE-REF Cr (constant offset 0.1025 kJ per Cr atom)"
        if "W" in els and float(F(b["T"])) >= 3600:
            return "STALE-REF W (T >= 3600 K)"
        return "FORMATION-COLUMN inconsistent with species + reference tables"
    return "ROW/SEQUENCE inconsistency (typo or numerical defect)"


rows = []
for fam in ["A", "B", "C", "D1", "D2"]:
    keys = set(map(tuple, sel.get(fam, [])))
    for b in res[fam]["bad"]:
        key = (b["table"], b.get("T", b.get("T1", "")), b.get("T2", ""), b.get("side", ""))
        T = b.get("T", b.get("T1", "")) + ("_" + b["T2"] if "T2" in b else "")
        thm = f"ThermoFarkas.janaf_{ident(b['table'])}_{fam}_{ident(T)}" if key in keys else ""
        rows.append(dict(family=fam, table=b["table"], formula=b["formula"], name=b["name"],
                         T=tdisp(b.get("T", b.get("T1"))), T2=b.get("T2", ""), side=b.get("side", ""),
                         gap=f"{b['gap']:.6g}", gap_exact=b["gap_exact"], category=category(fam, b),
                         book_checked=("same as web" if b["table"] in BOOK_SAME else
                                       "differs" if b["table"] in WEB_DIFFERS else ""),
                         sign_repair_removes=("yes" if (fam, b["table"], b.get("T", b.get("T1", "")), b.get("T2", ""),
                                                        b.get("side", "")) not in REPKEYS else "no"),
                         lean_theorem=thm))
with open(os.path.join(ROOT, "findings.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
from collections import Counter
c = Counter((r["category"].split(" ")[0]) for r in rows)
print(len(rows), c)
ct = Counter()
for cat in c:
    ct[cat] = len({r["table"] for r in rows if r["category"].startswith(cat)})
print("tables per category", ct)
print("tables total", len({r["table"] for r in rows}))
