"""
F1. Toilet compartments (604.8) vs. door maneuvering clearances (404.2.4.1).

Literal reading L:  604.8.1.2 / 604.8.2.2 "Toilet compartment doors, including door hardware,
shall comply with 404" -> 404.2.4 maneuvering clearance is required on BOTH sides of the
compartment door, so also on the compartment interior, where it must be clear of the water
closet (Advisory 604.3.2: "the water closet cannot overlap the required maneuvering clearance
for the door inside the room").

We ask z3 for every door position (front partition, either side partition), hinge end,
swing direction and Table 404.2.4.1 row, whether an interior maneuvering clearance fits.
Water-closet footprint: [c-a, c+a] x [0, p] (rear wall y=0, WC side wall x=0); a >= 0, p > 0
are PHYSICAL parameters (not set by the Standards); we report the largest p for which some
design complies.
"""
import itertools, json, sys
from z3 import *
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from ada import *

def model(kind, Wc_fix=None, Dc_fix=None, closer=True, latch=True, p_fix=None, a_fix=None, wall_hung=False, a_min=None):
    """Return list of (config, solver-ready constraints) for every discrete option."""
    out = []
    walls = ["front", "side_far"] if kind == "wheelchair" else ["front", "side_far", "side_wc"]
    for wall, hinge_low, swing, row in itertools.product(walls, [True, False], ["out", "in"], TABLE_404_2_4_1):
        side = "push" if swing == "out" else "pull"
        if row[1] != side:
            continue
        P, B, bside = row_dims(row, closer, latch)
        Wc, Dc, c, a, p, o, w = Reals("Wc Dc c a p o w")
        cs = [w >= DOOR_CLEAR_MIN, (a > 0) if a_min is None else (a >= a_min), p > 0]
        if kind == "wheelchair":
            cs += [Wc >= WCC_W, c >= WC_CL_MIN, c <= WC_CL_MAX]
            cs += [Dc >= (WCC_D_WALL if wall_hung else WCC_D_FLOOR)]
        else:
            cs += [Wc >= AMB_W_MIN, Wc <= AMB_W_MAX, Dc >= AMB_D_MIN, c >= WC_CL_AMB_MIN, c <= WC_CL_AMB_MAX]
        if Wc_fix is not None: cs.append(Wc == Wc_fix)
        if Dc_fix is not None: cs.append(Dc == Dc_fix)
        if p_fix is not None: cs.append(p == p_fix)
        if a_fix is not None: cs.append(a == a_fix)
        cs += [c + a <= Wc]
        # door opening along the wall, coordinate t in [0, len]
        L = Wc if wall == "front" else Dc
        cs += [o >= 0, o + w <= L]
        if kind == "wheelchair":
            # 604.8.1.2: opening 4 max from far side wall (front) / from front partition (side)
            cs.append(L - (o + w) <= WCC_DOOR_EDGE_MAX)
        # which end of the opening is the latch end?  hinge_low => hinge at t=o, latch at t=o+w
        beyond_low = (bside == "latch" and not hinge_low) or (bside == "hinge" and hinge_low)
        t0 = o - B if beyond_low else o
        t1 = o + w if beyond_low else o + w + B
        cs += [t0 >= 0, t1 <= L]
        # perpendicular extent into the compartment
        if wall == "front":
            # M = [t0,t1] x [Dc-P, Dc]; WC = [c-a,c+a] x [0,p]
            cs += [Dc - P >= 0]
            disj = Or(t1 <= c - a, t0 >= c + a, Dc - P >= p)
        elif wall == "side_far":
            # M = [Wc-P, Wc] x [t0,t1]
            cs += [Wc - P >= 0]
            disj = Or(Wc - P >= c + a, t1 <= 0, t0 >= p)
        else:  # side wall on the WC side, x = 0
            cs += [P <= Wc]
            disj = Or(P <= c - a, t0 >= p)
        cs.append(disj)
        if swing == "in" and kind == "wheelchair" and Wc_fix == WCC_W and Dc_fix in (WCC_D_WALL, WCC_D_FLOOR):
            # at the minimum size the whole compartment is the minimum required area:
            # 604.8.1.2 "shall not swing into the minimum required compartment area"
            cs.append(False)
        out.append(((wall, "hinge_low" if hinge_low else "hinge_high", swing, row[0], row[1], P, B, bside), cs, (Wc, Dc, c, a, p, o, w)))
    return out

def feasible(kind, **kw):
    res = []
    for cfg, cs, v in model(kind, **kw):
        s = Solver(); s.add(cs)
        if s.check() == sat:
            m = s.model()
            res.append((cfg, {str(x): str(m.eval(x, model_completion=True)) for x in v}))
    return res

def max_p(kind, **kw):
    best = None
    for cfg, cs, v in model(kind, **kw):
        o = Optimize(); o.add(cs); h = o.maximize(v[4])
        if o.check() == sat:
            val = o.upper(h)
            best = val if best is None else (val if str(best) < str(val) else best)
            print("   ", cfg, "sup p =", val)
    return best

if __name__ == "__main__":
    R = {}
    print("== Ambulatory compartment (604.8.2), closer+latch (self-closing, latch per 604.8.2.2) ==")
    r = feasible("ambulatory", closer=True, latch=True); print("  feasible configs:", len(r)); R["amb_closer_latch_any_depth"] = len(r)
    print("== Ambulatory, NO closer/latch adders, any depth ==")
    r = feasible("ambulatory", closer=False, latch=False)
    for cfg, m in r[:3]: print("  ", cfg, m)
    R["amb_nocloser_configs"] = sorted(set(c[:5] for c, _ in r))
    print("  configs:", R["amb_nocloser_configs"])
    print("== Ambulatory, no adders, depth = 60 (minimum): sup of WC projection p ==")
    for cfg, cs, v in model("ambulatory", closer=False, latch=False, Dc_fix=60):
        o = Optimize(); o.add(cs); h = o.maximize(v[4])
        if o.check() == sat: print("  ", cfg[:5], "p <=", o.upper(h))
    for D in (WCC_D_FLOOR, WCC_D_WALL):
        for cl in (True, False):
            print(f"== Wheelchair compartment 60 x {D}, closer=latch={cl}: configs that fit, with sup p ==")
            sup = {}
            for cfg, cs, v in model("wheelchair", Wc_fix=60, Dc_fix=D, closer=cl, latch=cl, wall_hung=(D == WCC_D_WALL)):
                o = Optimize(); o.add(cs); h = o.maximize(v[4])
                if o.check() == sat:
                    sup[str(cfg[:5])] = str(o.upper(h))
            for k, val in sup.items(): print("  ", k, "p <", val)
            R[f"wcc_60x{D}_closer{cl}"] = sup
    # witness: with a realistic floor-mounted WC (p=28, a=7), what is the smallest compartment
    # satisfying the literal reading?  minimise Wc + Dc then area by scan.
    print("== Smallest wheelchair compartment satisfying literal reading, WC p=28, a=7.5, closer+latch ==")
    best = None
    for Wc in range(60, 100):
        for Dc in range(59, 110):
            if best and Wc * Dc >= best[0]: break
            ok = None
            for cfg, cs, v in model("wheelchair", Wc_fix=Wc, Dc_fix=Dc, closer=True, latch=True, p_fix=28, a_fix=Q(15, 2)):
                if cfg[2] == "in":
                    continue  # conservative: out-swinging only (in-swing needs extra area anyway)
                s = Solver(); s.add(cs)
                if s.check() == sat:
                    ok = (cfg, {str(x): str(s.model().eval(x, model_completion=True)) for x in v}); break
            if ok:
                if best is None or Wc * Dc < best[0]: best = (Wc * Dc, Wc, Dc, ok)
                break
    print("  ", best)
    R["min_wcc_literal_p28"] = str(best)
    json.dump(R, open(__file__.rsplit('/', 2)[0] + "/data/f1_compartments.json", "w"), indent=1, default=str)
