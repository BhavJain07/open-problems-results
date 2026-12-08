"""Check E: every grid row of a composite (cr,l) table must coincide, within rounding, with
the same-T row of at least one of the single-phase tables (cr / l) of the same formula,
for the absolute columns Cp and S (H-H(Tr) and gef use table-specific H(Tr)).
A failure means two published values of one quantity are mutually exclusive."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import janaf, check
from collections import defaultdict

tabs = janaf.load_all(os.path.join(check.DATA, "janaf"))
by = defaultdict(list)
for t in tabs.values():
    c = t.composition()
    if c:
        base = t.formula[:t.formula.index("(")]
        by[base].append((c[2], t))
n = 0
bad = []
for base, lst in by.items():
    comps = [t for ph, t in lst if ph == "cr,l"]
    singles = [t for ph, t in lst if ph in ("cr", "l")]
    for ct in comps:
        sm = [check.rowmap(s) for s in singles]
        for T, rs in check.rowmap(ct).items():
            if len(rs) != 1 or T == 0:
                continue
            r = rs[0]
            cands = [m[T][0] for m in sm if T in m and len(m[T]) == 1]
            if not cands:
                continue
            for col in ("Cp", "S"):  # dH, gef are relative to each table's own H(Tr)
                if col not in r.v:
                    continue
                n += 1
                v, u = r.v[col][:2]
                ok = any(col in c.v and abs(c.v[col][0] - v) <= u + c.v[col][1] for c in cands)
                if not ok:
                    bad.append(dict(table=ct.id, formula=ct.formula, T=str(T), col=col, value=r.v[col][2],
                                    others=[(s.id, c.v[col][2]) for s, c in zip(singles, cands) if col in c.v]))
print("E checks:", n, "infeasible:", len(bad), "tables:", len({b['table'] for b in bad}))
for b in bad[:40]:
    print(b)
json.dump(dict(n=n, bad=bad), open(os.path.join(check.HERE, "..", "results_composite.json"), "w"), indent=1)
