"""
F4. Single-user toilet room (603, 604, 606, 404.2.4, 304): minimum room under each reading.

Room [0,W] x [0,D].  WC against side wall x=0 and rear wall y=0.
Readings (each a switch):
  O  door maneuvering clearance M may overlap the WC clearance (604.3.1) and the lavatory clear
     floor space:   'perm'  (no provision forbids it; Access Board Guide ch.3 says clear floor
     spaces may overlap door maneuvering clearances)  /  'strict' (expressio unius: 603.2.2 and
     604.3.2 enumerate what may overlap and door maneuvering clearance is not in either list).
  K  Table 404.2.4.1 adders apply ("closer and latch provided"; 213.2.1 requires privacy latches
     on unisex rooms, so K=True iff a closer is fitted).
  S  door swing: 'out' (inside = push side) / 'in' (inside = pull side; 603.2.3 + Exception 2).
Physical assumptions (NOT from the Standards; varied in the sensitivity run):
  WC footprint half-width a = 7, projection p = 28 (floor-mounted elongated bowl);
  wall-hung lavatory 20 wide x 20 deep with compliant knee/toe space under its full projection
  (so it is transparent to turning space and clear floor space but an obstruction for M);
  door leaf = clear width + 2.
"""
import itertools, sys, json, time
from z3 import *
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from ada import *

A_WC, P_WC = 7, 28
LAV_W, LAV_D = 20, 20
LEAF_EXTRA = 2
R = 30

def rect_disjoint(r1, r2):
    (a0, a1, b0, b1), (c0, c1, d0, d1) = r1, r2
    return Or(a1 <= c0, c1 <= a0, b1 <= d0, d1 <= b0)

def zmax(*xs):
    m = xs[0]
    for x in xs[1:]:
        m = If(x > m, x, m)
    return m

def circle_rect_disjoint(cx, cy, r, rect):
    x0, x1, y0, y1 = rect
    dx = zmax(x0 - cx, RealVal(0), cx - x1)
    dy = zmax(y0 - cy, RealVal(0), cy - y1)
    return dx * dx + dy * dy >= r * r

def wall_frame(wall, W, D):
    """map (t along wall, n into room) -> (x,y) rectangle builder for each wall."""
    if wall == "rear":   # y=0, t=x
        return lambda t0, t1, n0, n1: (t0, t1, n0, n1), W
    if wall == "front":  # y=D, t=x
        return lambda t0, t1, n0, n1: (t0, t1, D - n1, D - n0), W
    if wall == "left":   # x=0, t=y
        return lambda t0, t1, n0, n1: (n0, n1, t0, t1), D
    if wall == "right":  # x=W, t=y
        return lambda t0, t1, n0, n1: (W - n1, W - n0, t0, t1), D

def build(W, D, O, K, S, wc=(A_WC, P_WC), lav_walls=("rear", "right", "front", "left"),
          door_walls=("rear", "right", "front", "left"), exc2_overlap=True, cfix=16):
    a_wc, p_wc = wc
    s = Solver()
    c = RealVal(cfix); assert WC_CL_MIN <= cfix <= WC_CL_MAX
    WCF = (c - a_wc, c + a_wc, RealVal(0), RealVal(p_wc))
    WCC = (RealVal(0), RealVal(WC_CLEAR_W), RealVal(0), RealVal(WC_CLEAR_D))
    s.add(W >= WC_CLEAR_W, D >= WC_CLEAR_D)
    # --- lavatory
    lw = Int("lavwall"); u = Real("u"); k = Real("k")
    s.add(k >= 17, k <= LAV_D)  # 306.2.3 toe clearance 17 min under the element
    lav_opts = []
    for i, wall in enumerate(lav_walls):
        f, Lw = wall_frame(wall, W, D)
        LF = f(u - LAV_W / 2, u + LAV_W / 2, 0, LAV_D)
        CFS = f(u - CFS_W / 2, u + CFS_W / 2, LAV_D - k, LAV_D - k + CFS_L)
        cons = [u - CFS_W / 2 >= 0, u + CFS_W / 2 <= Lw,
                rect_disjoint(LF, WCC),           # 604.3.2: no other fixture in WC clearance
                rect_disjoint(CFS, WCF)]          # CFS clear of the WC itself
        lav_opts.append((i, LF, CFS, cons))
    # --- door
    door_opts = []
    o = Real("o"); w = RealVal(DOOR_CLEAR_MIN)  # minimum clear width dominates
    side = "push" if S == "out" else "pull"
    for wall, hinge_low, row in itertools.product(door_walls, [True, False], TABLE_404_2_4_1):
        if row[1] != side:
            continue
        P, B, bside = row_dims(row, K, K)
        f, Lw = wall_frame(wall, W, D)
        beyond_low = (bside == "latch" and not hinge_low) or (bside == "hinge" and hinge_low)
        t0 = o - B if beyond_low else o
        t1 = o + w if beyond_low else o + w + B
        M = f(t0, t1, 0, P)
        cons = [o >= 0, o + w <= Lw, t0 >= 0, t1 <= Lw]
        # grab bars: side wall bar must reach 54 from rear wall; rear bar to c+24 (604.5)
        if wall == "left": cons.append(o >= 54)
        if wall == "rear": cons.append(o >= c + 24)
        cons.append(rect_disjoint(M, WCF))
        arc = None
        if S == "in":
            L = w + LEAF_EXTRA
            h = o if hinge_low else o + w        # hinge point along wall
            arc = (f, h, L, hinge_low)
        door_opts.append(((wall, "hl" if hinge_low else "hh", row[0], P, B), M, cons, arc))
    # --- turning circle
    # The circle interacts only with the WC footprint (lavatory knee/toe space is usable, 304.3.1;
    # doors may swing into it, 304.4/603.2.3; maneuvering clearances may overlap it).  The WC is in
    # the corner at the origin, so the best centre is (W-R, D-R); feasibility <=> that centre is at
    # distance >= R from the WC footprint.  This is decided exactly in rationals by circle_ok().
    cx, cy = W - R, D - R
    s.add(W >= 2 * R, D >= 2 * R)
    s.add(circle_rect_disjoint(cx, cy, R, WCF))
    # --- combine
    def arc_disjoint(arc, rect_tn_getter):
        pass
    choices = []
    for (li, LF, CFS, lcons) in lav_opts:
        for (dcfg, M, dcons, arc) in door_opts:
            cons = lcons + dcons + [rect_disjoint(M, LF)]   # no element in M (Guide ch.6)
            if O == "strict":
                cons += [rect_disjoint(M, WCC), rect_disjoint(M, CFS)]
            if arc is not None:
                f, h, L, hinge_low = arc
                # door sweep, in (t,n) coords of the door wall; test rects in xy -> convert
                def swept_clear(rect_xy, f=f, h=h, L=L, hinge_low=hinge_low, wall=dcfg[0]):
                    x0, x1, y0, y1 = rect_xy
                    if wall == "rear":  t0_, t1_, n0_ = x0, x1, y0
                    elif wall == "front": t0_, t1_, n0_ = x0, x1, D - y1
                    elif wall == "left": t0_, t1_, n0_ = y0, y1, x0
                    else: t0_, t1_, n0_ = y0, y1, W - x1
                    if hinge_low:   # leaf sweeps t in [h, h+L]
                        dt = zmax(t0_ - h, RealVal(0))
                        return Or(t1_ <= h, dt * dt + n0_ * n0_ >= L * L)
                    else:
                        dt = zmax(h - t1_, RealVal(0))
                        return Or(t0_ >= h, dt * dt + n0_ * n0_ >= L * L)
                cons += [swept_clear(WCF), swept_clear(LF)]       # physical
                # 603.2.3 Exception 2: a 30x48 CFS within the room beyond the arc
                ex, ey, ew, eh = Reals("ex ey ew eh")
                E = (ex, ex + ew, ey, ey + eh)
                cons += [Or(And(ew == 30, eh == 48), And(ew == 48, eh == 30)),
                         ex >= 0, ey >= 0, ex + ew <= W, ey + eh <= D,
                         swept_clear(E), rect_disjoint(E, WCF)]
                if not exc2_overlap:
                    cons += [rect_disjoint(E, WCC), rect_disjoint(E, CFS)]
            sel = Bool(f"ch_{li}_{len(choices)}")
            choices.append((sel, (li, dcfg)))
            s.add(Implies(sel, And(cons)))
    s.add(Or([c_[0] for c_ in choices]))
    return s, choices, dict(c=c, u=u, k=k, o=o, w=w, cx=cx, cy=cy)

def check(Wv, Dv, O, K, S, **kw):
    s, ch, v = build(RealVal(Wv), RealVal(Dv), O, K, S, **kw)
    s.set("timeout", 60000)
    r = s.check()
    if r == sat:
        m = s.model()
        pick = [cfg for sel, cfg in ch if is_true(m.eval(sel, model_completion=True))][0]
        vals = {kk: str(m.eval(x, model_completion=True)) for kk, x in v.items()}
        for nm in ("ex", "ey", "ew", "eh"):
            vals[nm] = str(m.eval(Real(nm), model_completion=True))
        return "sat", pick, vals
    return str(r), None, None

def min_room(O, K, S, maxdim=120, **kw):
    pairs = sorted(((Wv * Dv, Wv, Dv) for Wv in range(60, maxdim + 1) for Dv in range(56, maxdim + 1)))
    for area, Wv, Dv in pairs:
        r, pick, vals = check(Wv, Dv, O, K, S, **kw)
        if r == "sat":
            return dict(area_in2=area, area_ft2=round(area / 144, 2), W=Wv, D=Dv, cfg=pick, vals=vals)
        if r != "unsat":
            print("   unknown at", Wv, Dv)
    return None

if __name__ == "__main__":
    out = {}
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("doj", "all"):
        # DOJ 2008 NPRM Plan 1B: 7'0" x 5'0" out-swing; Plan 2B: 7'0" x 6'6" in-swing w/ Exc.2
        for (Wv, Dv, S) in [(84, 60, "out"), (60, 84, "out"), (84, 78, "in"), (78, 84, "in")]:
            for O in ("perm", "strict"):
                for K in (False, True):
                    r = check(Wv, Dv, O, K, S)
                    print(f"DOJ-size {Wv}x{Dv} swing={S} O={O} closer+latch={K}: {r[0]} {r[1] or ''}", flush=True)
                    out[f"doj_{Wv}x{Dv}_{S}_{O}_{K}"] = r
    if which in ("min", "all"):
        for S in ("out", "in"):
            for O in ("perm", "strict"):
                for K in (False, True):
                    t = time.time()
                    r = min_room(O, K, S)
                    print(f"MIN swing={S} O={O} closer+latch={K}: {r and (r['W'], r['D'], r['area_ft2'], r['cfg'])} [{time.time()-t:.0f}s]", flush=True)
                    out[f"min_{S}_{O}_{K}"] = r
    json.dump(out, open(__file__.rsplit('/', 2)[0] + f"/data/f4_toilet_room_{which}.json", "w"), indent=1, default=str)


def check_split(Wv, Dv, O, K, S, **kw):
    """Same as check() but one small solver call per discrete choice (faster for in-swing)."""
    s, ch, v = build(RealVal(Wv), RealVal(Dv), O, K, S, **kw)
    base = s.assertions()
    for sel, cfg in ch:
        t = Solver(); t.set("timeout", 20000)
        t.add(base); t.add(sel)
        r = t.check()
        if r == sat:
            m = t.model()
            vals = {kk: str(m.eval(x, model_completion=True)) for kk, x in v.items()}
            for nm in ("ex", "ey", "ew", "eh"):
                vals[nm] = str(m.eval(Real(nm), model_completion=True))
            return "sat", cfg, vals
        if r == unknown:
            return "unknown", cfg, None
    return "unsat", None, None
