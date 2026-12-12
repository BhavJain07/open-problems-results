"""Independent cross-check of solve.py with the Z3 optimiser.

For every state, year and court scenario (MIN/MAX), the constraint system is encoded directly in Z3:
  integer t_e in [0, CAP] per event; t_e >= t_p for predecessors; t_e <= D_e(t_anchor), where D_e is
  tabulated per anchor day from the calendar (business days, holidays, absolute and federal dates).
Checks:
  (L) the greatest solution of the full system equals solve.solve_L (maximise the sum; the solution
      set is a lattice, so the sum maximiser is the componentwise maximum);
  (G) for each event e, maximising t_e over the system restricted to e's ancestors (without e's
      successors) equals solve.solve_G's latest(e).
Unbounded values are represented by CAP.
Run with the project venv: .venv/bin/python -I src/z3check.py
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z3  # noqa: E402
import solve as SV  # noqa: E402

CAP = 400
HORIZON = 200


def zmax(a, b):
    return z3.If(a >= b, a, b)


def zmin(a, b):
    return z3.If(a <= b, a, b)


def build(S, cal, scenario, relax):
    """relax=False: the full system (L).  relax=True: t_e <= max(D_e, preds) (G)."""
    ev, order = SV.topo(S)
    t = {i: z3.Int("t_" + i) for i in order}
    # events with no predecessors anchored at E may have pre-election deadlines (e.g. receipt by E-1)
    cons = [t[i] >= (-60 if not SV.lbs_of(ev[i]) and SV.anchor_of(ev[i]) == "E" else 0) for i in order] + [t[i] <= CAP for i in order]
    fresh = [0]

    def bound(dl, i, a, pmax):
        ty = dl.get("type")
        if ty == "none":
            return zmax(pmax, z3.IntVal(0)) if scenario == "MIN" else z3.IntVal(CAP)
        if ty in ("min_of", "max_of"):
            bs = [bound(o, i, a, pmax) for o in dl["options"]]
            out = bs[0]
            for b in bs[1:]:
                out = zmin(out, b) if ty == "min_of" else zmax(out, b)
            return out
        fresh[0] += 1
        u = z3.Int("u_%s_%d" % (i, fresh[0]))
        if a == "E" or ty != "offset":
            v = cal.D(dl, 0, 0, scenario)
            cons.append(u == (CAP if v == math.inf else int(v)))
        else:
            cons.append(t[a] <= HORIZON)
            for x in range(-60, HORIZON + 1):
                v = cal.D(dl, x, 0, scenario)
                cons.append(z3.Implies(t[a] == x, u == (CAP if v == math.inf else int(v))))
        return u

    for i in order:
        e = ev[i]
        preds = SV.preds_of(e)
        pmax = z3.IntVal(0 if SV.lbs_of(e) or SV.anchor_of(e) != "E" else -60)
        if SV.lb_E(e) is not None:
            pmax = z3.IntVal(SV.lb_E(e))
        for p, k in SV.lbs_of(e):
            cons.append(t[i] >= t[p] + k)
            pmax = zmax(pmax, t[p] + k)
        if SV.lb_E(e) is not None:
            cons.append(t[i] >= SV.lb_E(e))
        a = SV.anchor_of(e)
        ub = bound(e["deadline"], i, a, pmax)
        cons.append(t[i] <= (zmax(ub, pmax) if relax else ub))
    return t, order, cons


def as_val(v):
    return math.inf if v >= HORIZON - 50 else v


def check_state(S, year):
    S = SV.state_law_only(S)
    problems = []
    for sc in ("MIN", "MAX"):
        cal = SV.Cal(S, year, roll=False)
        g, _ = SV.solve_G(S, cal, sc)
        l, unsat = SV.solve_L(S, cal, sc, g)
        for name, ref, relax in (("G", g, True), ("L", l, False)):
            t, order, cons = build(S, cal, sc, relax)
            o = z3.Optimize()
            o.add(cons)
            o.maximize(z3.Sum(list(t.values())))
            if o.check() != z3.sat:
                if not (name == "L" and unsat):
                    problems.append((sc, name, "unsat"))
                continue
            m = o.model()
            for i in order:
                zi = as_val(m[t[i]].as_long())
                if (ref[i] if ref[i] < HORIZON - 50 else math.inf) != zi:
                    problems.append((sc, name, i, ref[i], zi))
    return problems


def main(argv):
    states = SV.load_states(argv[1:] or None)
    bad = 0
    for st, S in states.items():
        for y in SV.YEARS:
            p = check_state(S, y)
            if p:
                bad += 1
                print(st, y, "MISMATCH", p[:5])
        print(st, "checked", flush=True)
    print("TOTAL mismatching state-years:", bad)


if __name__ == "__main__":
    main(sys.argv)
