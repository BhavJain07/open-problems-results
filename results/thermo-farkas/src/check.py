"""Exact interval-consistency checks of NIST-JANAF tables.

A check is a linear identity  sum_j c_j x_j = d  among *true* (unrounded)
quantities x_j, each known only to lie in its rounding interval
[v_j - u_j, v_j + u_j].  The identity is satisfiable iff
    min_box(sum c_j x_j) <= d <= max_box(sum c_j x_j).
If not, the single multiplier y = +-1 on the identity together with the bound
multipliers |c_j| is a Farkas certificate; the 'gap' is the amount by which it
fails.  All arithmetic is exact (fractions.Fraction).

Check families
  A  row identity      -[G-H(Tr)]/T = S - 1000 (H-H(Tr))/T
  B  log Kf            log Kf = -1000 dfG / (R T ln 10),  R in [8.3142,8.3146]
  C  second law pair   T_i (S_j-S_i) <= 1000 (H_j-H_i) <= T_j (S_j-S_i)
                       (consecutive rows; assumes Cp >= 0, latent heats >= 0)
  D1 formation enthalpy  dfH(T) - dfH(Tr) = [H-H(Tr)]_sp(T) - sum nu_e [H-H(Tr)]_ref,e(T)
  D2 formation Gibbs     dfG(T) = dfH(T) - T (S_sp(T) - sum nu_e S_ref,e(T)) / 1000
"""
from fractions import Fraction as F
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import janaf

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

R_LO, R_HI = F("8.3142"), F("8.3146")
LN10_LO, LN10_HI = F("2.302585092"), F("2.302585094")
TR = F("298.15")


def Tbox(tok_T):
    """Grid temperatures (integers and 298.15) are exact; any other printed T
    (transition temperatures) is rounded, so it gets a half-ulp interval."""
    v, u = janaf.val(tok_T)
    if tok_T.strip() == "298.15" or "." not in tok_T:
        return v, v
    return v - u, v + u


def lin_range(terms):
    """terms: list of (coef, value, halfulp). returns (min,max) of sum c x."""
    lo = hi = F(0)
    for c, v, u in terms:
        a, b = c * (v - u), c * (v + u)
        lo += min(a, b)
        hi += max(a, b)
    return lo, hi


def mkterm(c, cell):
    v, u, tok = cell
    return (c, v, u, tok)


results = {"A": [0, []], "B": [0, []], "C": [0, []], "D1": [0, []], "D2": [0, []]}


def record(fam, tab, info, lo, hi, d=F(0)):
    results[fam][0] += 1
    if lo > d or hi < d:
        gap = lo - d if lo > d else d - hi
        info.update(table=tab.id, formula=tab.formula, name=tab.name,
                    lo=str(lo), hi=str(hi), gap=float(gap), gap_exact=str(gap))
        results[fam][1].append(info)


def first_token_T(row):
    return row.line.split()[0]


def check_table(tab):
    rows = tab.rows
    for r in rows:
        Ttok = first_token_T(r)
        Tlo, Thi = Tbox(Ttok)
        v = r.v
        # ---- A: gef = S - 1000 dH / T -------------------------------------
        if Tlo > 0 and all(k in v for k in ("S", "gef", "dH")):
            S, us = v["S"][0], v["S"][1]
            g, ug = v["gef"][0], v["gef"][1]
            h, uh = v["dH"][0], v["dH"][1]
            if r.T == TR and h == 0:
                uh = F(0)  # H-H(Tr) = 0 at Tr by definition
            # residual g - S + 1000 h / T ; min/max over box incl. T interval
            cands = [1000 * hh / TT for hh in (h - uh, h + uh) for TT in (Tlo, Thi)]
            lo = (g - ug) - (S + us) + min(cands)
            hi = (g + ug) - (S - us) + max(cands)
            record("A", tab, dict(T=Ttok, line=r.line, lineno=r.lineno, Texact=(Tlo == Thi),
                                  vars=[["S", v["S"][2], str(us)], ["gef", v["gef"][2], str(ug)],
                                        ["dH", v["dH"][2], str(uh)]]), lo, hi)
        # ---- B: logK = -1000 fG/(R T ln10) --------------------------------
        if Tlo > 0 and all(k in v for k in ("fG", "logK")):
            g, ug = v["fG"][0], v["fG"][1]
            k, uk = v["logK"][0], v["logK"][1]
            cands = [-1000 * gg / (RR * TT * LL) for gg in (g - ug, g + ug)
                     for RR in (R_LO, R_HI) for TT in (Tlo, Thi) for LL in (LN10_LO, LN10_HI)]
            # feasible iff [min,max] of rhs meets [k-uk, k+uk]
            lo = min(cands) - (k + uk)
            hi = max(cands) - (k - uk)
            record("B", tab, dict(T=Ttok, line=r.line, lineno=r.lineno, Texact=(Tlo == Thi),
                                  vars=[["fG", v["fG"][2], str(ug)], ["logK", v["logK"][2], str(uk)]]), lo, hi)
    # ---- C: consecutive-row second-law sandwich ---------------------------
    for r1, r2 in zip(rows, rows[1:]):
        if not all(k in r.v for r in (r1, r2) for k in ("S", "dH")):
            continue
        T1lo, _ = Tbox(first_token_T(r1))
        _, T2hi = Tbox(first_token_T(r2))
        S1, u1 = r1.v["S"][:2]
        S2, u2 = r2.v["S"][:2]
        H1, w1 = r1.v["dH"][:2]
        H2, w2 = r2.v["dH"][:2]
        if r1.T == TR and H1 == 0: w1 = F(0)
        if r2.T == TR and H2 == 0: w2 = F(0)
        if r1.T > r2.T:
            continue
        # f1 = 1000(H2-H1) - T1lo (S2-S1) >= 0 must be satisfiable
        # f2 = T2hi (S2-S1) - 1000(H2-H1) >= 0 must be satisfiable
        # both together: joint feasibility of a 4-variable box LP; we test each
        # inequality separately (sound: if either is unsatisfiable the pair is)
        info = dict(T1=first_token_T(r1), T2=first_token_T(r2), line1=r1.line, line2=r2.line,
                    lineno1=r1.lineno, lineno2=r2.lineno, T1lo=str(T1lo), T2hi=str(T2hi),
                    vars=[["S1", r1.v["S"][2], str(u1)], ["S2", r2.v["S"][2], str(u2)],
                          ["H1", r1.v["dH"][2], str(w1)], ["H2", r2.v["dH"][2], str(w2)]])
        lo1, hi1 = lin_range([(F(1000), H2, w2), (F(-1000), H1, w1), (-T1lo, S2, u2), (T1lo, S1, u1)])
        results["C"][0] += 1
        if hi1 < 0:
            info2 = dict(info, side="lower: 1000 dH >= T1 dS", gap=float(-hi1), gap_exact=str(-hi1),
                         table=tab.id, formula=tab.formula, name=tab.name)
            results["C"][1].append(info2)
        lo2, hi2 = lin_range([(T2hi, S2, u2), (-T2hi, S1, u1), (F(-1000), H2, w2), (F(1000), H1, w1)])
        if hi2 < 0:
            info2 = dict(info, side="upper: 1000 dH <= T2 dS", gap=float(-hi2), gap_exact=str(-hi2),
                         table=tab.id, formula=tab.formula, name=tab.name)
            results["C"][1].append(info2)


def ref_tables(tabs):
    refs = {}
    for t in tabs.values():
        c = t.composition()
        if c and c[2] == "ref" and c[1] == 0 and len(c[0]) == 1:
            (el, n), = c[0].items()
            refs[el] = (t, n)
    return refs


def electron_rows():
    rows = {}
    for cells in janaf.load_electron(os.path.join(DATA, "electron.html")):
        if len(cells) >= 8 and all(janaf.is_num(c) for c in cells[1:5]):
            T = janaf.val(cells[0])[0]
            rows[T] = {"S": janaf.val(cells[2]) + (cells[2],), "dH": janaf.val(cells[4]) + (cells[4],)}
    return rows


def rowmap(tab):
    m = {}
    for r in tab.rows:
        tok = first_token_T(r)
        if Tbox(tok)[0] != Tbox(tok)[1]:
            continue  # only grid temperatures
        m.setdefault(r.T, []).append(r)
    return m


def check_formation(tabs):
    refs = ref_tables(tabs)
    erows = electron_rows()
    refmaps = {el: rowmap(t) for el, (t, n) in refs.items()}
    nskip = 0
    for t in tabs.values():
        c = t.composition()
        if not c:
            nskip += 1; continue
        comp, charge, phase = c
        if phase == "ref":
            continue
        if any(el not in refs for el in comp):
            nskip += 1; continue
        nu = {el: F(n, refs[el][1]) for el, n in comp.items()}
        rm = rowmap(t)
        r298 = rm.get(TR, [None])[0]
        if r298 is None or "fH" not in r298.v:
            continue
        for T, rs in rm.items():
            if len(rs) != 1:
                continue
            r = rs[0]
            if T == 0:
                continue
            refrows = {}
            ok = True
            for el in nu:
                rr = refmaps[el].get(T)
                if not rr or len(rr) != 1 or not all(k in rr[0].v for k in ("S", "dH")):
                    ok = False; break
                refrows[el] = rr[0].v
            if charge != 0:
                if T not in erows:
                    ok = False
                else:
                    refrows["e-"] = erows[T]
            if not ok:
                continue
            nue = dict(nu)
            if charge != 0:
                nue["e-"] = F(-charge)
            v = r.v
            # D1:  fH(T) - fH(Tr) - dH_sp(T) + sum nu dH_ref(T) = 0
            if all(k in v for k in ("fH", "dH")) and T != TR:
                L = [("fH", F(1), v["fH"]), ("fH298", F(-1), r298.v["fH"]), ("dH", F(-1), v["dH"])]
                for el, n in nue.items():
                    L.append(("dH_" + el, n, refrows[el]["dH"]))
                lo, hi = lin_range([(c, x[0], x[1]) for _, c, x in L])
                record("D1", t, dict(T=str(T), line=r.line, lineno=r.lineno, line298=r298.line,
                                     refs={e: (refs[e][0].id if e != "e-" else "electron") for e in nue},
                                     lin=[[lab, str(c), x[2], str(x[1])] for lab, c, x in L]), lo, hi)
            # D2:  fG - fH + T/1000 (S_sp - sum nu S_ref) = 0
            if all(k in v for k in ("fG", "fH", "S")):
                L = [("fG", F(1), v["fG"]), ("fH", F(-1), v["fH"]), ("S", T / 1000, v["S"])]
                for el, n in nue.items():
                    L.append(("S_" + el, -n * T / 1000, refrows[el]["S"]))
                lo, hi = lin_range([(c, x[0], x[1]) for _, c, x in L])
                record("D2", t, dict(T=str(T), line=r.line, lineno=r.lineno,
                                     refs={e: (refs[e][0].id if e != "e-" else "electron") for e in nue},
                                     lin=[[lab, str(c), x[2], str(x[1])] for lab, c, x in L]), lo, hi)
    return nskip


def main():
    tabs = janaf.load_all(os.path.join(DATA, "janaf"))
    print("tables:", len(tabs))
    for t in tabs.values():
        check_table(t)
    nskip = check_formation(tabs)
    print("formation: skipped (unparsed formula / missing ref):", nskip)
    for fam, (n, bad) in results.items():
        print(f"{fam}: {n} checks, {len(bad)} infeasible, {len(set(b['table'] for b in bad))} tables")
    json.dump({k: {"n": n, "bad": b} for k, (n, b) in results.items()},
              open(os.path.join(HERE, "..", "results.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
