#!/usr/bin/env python3
"""Exact (rational, integer-cent) audit of IRS Publication 15-T.

Usage: check.py <year> [--json out.json]

Inputs: data/t<year>.json (pdfplumber extraction, cross-validated against
poppler), data/revproc.json (IRC 1(j) tables and standard deductions parsed
from the Rev. Proc.), data/p15t-<year>.txt (for the W-4 design constants).

All arithmetic is in fractions.Fraction over integer cents.  Nothing is
floating point.
"""
import json
import math
import re
import sys
from fractions import Fraction as F
from collections import defaultdict, Counter

ROOT = __file__.rsplit("/scripts/", 1)[0]
N = {"WEEKLY": 52, "BIWEEKLY": 26, "SEMIMONTHLY": 24, "MONTHLY": 12,
     "QUARTERLY": 4, "SEMIANNUAL": 2, "ANNUAL": 1, "DAILY": 260}
STATUSES = ["MFJ", "HOH", "S"]


def usd(c):
    """Format a Fraction of cents as dollars (exact if not a whole cent)."""
    c = F(c)
    if c.denominator == 1:
        s = "-" if c < 0 else ""
        a = abs(c.numerator)
        return f"{s}${a // 100:,}.{a % 100:02d}"
    return f"${float(c) / 100:,.6f}"


def rhu(x, unit):
    """Round half up (x >= 0 assumed by callers) to a multiple of `unit` cents."""
    return math.floor(F(x) / unit + F(1, 2)) * unit


# --------------------------------------------------------------------------
# Piecewise-linear schedules
# --------------------------------------------------------------------------
class Sched:
    """rows: list of dicts A,B,C,D,E in integer cents / integer percent."""

    def __init__(self, rows, name):
        self.rows = rows
        self.name = name

    def row_of(self, x):
        for i in range(len(self.rows) - 1, -1, -1):
            if x >= self.rows[i]["A"]:
                return i
        return 0

    def __call__(self, x):
        x = F(x)
        if x <= 0:
            return F(0)
        r = self.rows[self.row_of(x)]
        return F(r["C"]) + F(r["D"], 100) * (x - r["E"])

    def left_limit(self, x):
        """lim_{t->x-} f(t), using the row that contains points just below x."""
        x = F(x)
        i = self.row_of(x)
        if self.rows[i]["A"] == x and i > 0:
            i -= 1
        r = self.rows[i]
        return F(r["C"]) + F(r["D"], 100) * (x - r["E"])

    def breaks(self):
        return [F(r["A"]) for r in self.rows]


def tax_rp(rp, ti):
    """Exact IRC 1(j) tax on taxable income ti (cents), from Rev. Proc. thresholds
    and rates only (bases recomputed, not read)."""
    ti = F(ti)
    if ti <= 0:
        return F(0)
    thr, rate = rp["thr"], rp["rate"]
    t = F(0)
    for i in range(len(thr)):
        lo = F(thr[i])
        hi = F(thr[i + 1]) if i + 1 < len(thr) else None
        if ti <= lo:
            break
        top = ti if hi is None or ti < hi else hi
        t += F(rate[i], 100) * (top - lo)
    return t


# --------------------------------------------------------------------------
def load(year):
    d = json.load(open(f"{ROOT}/data/t{year}.json"))
    rp = json.load(open(f"{ROOT}/data/revproc.json"))[str(year)]
    txt = re.sub(r"\s+", " ", open(f"{ROOT}/data/p15t-{year}.txt").read())
    m = re.search(r"enter \$([\d,]+) if the taxpayer is married filing jointly or \$([\d,]+) otherwise", txt)
    off = {"MFJ": int(m.group(1).replace(",", "")) * 100,
           "S": int(m.group(2).replace(",", "")) * 100,
           "HOH": int(m.group(2).replace(",", "")) * 100}
    m = re.search(r"Multiply line 1j by \$([\d,]+)", txt)
    allow = int(m.group(1).replace(",", "")) * 100
    return d, rp, off, allow


class Report:
    def __init__(self):
        self.items = defaultdict(list)
        self.summary = {}

    def add(self, sec, **kw):
        self.items[sec].append(kw)


# --------------------------------------------------------------------------
# Check 2: annual schedules vs IRC 1(j) / Rev. Proc. / W-4 design
# --------------------------------------------------------------------------
def check_annual(d, rp, off, R):
    out = {}
    for s in STATUSES:
        st = rp[s]
        sd = st and rp["SD"][s]
        # Rev. Proc. self-consistency: printed base = cumulative tax
        for i, b in enumerate(st["base"]):
            if F(b) != tax_rp(st, st["thr"][i]):
                R.add("revproc_base", status=s, row=i, printed=usd(b),
                      cumulative=usd(tax_rp(st, st["thr"][i])))
        for kind in ("std", "cb"):
            rows = d["annual"][s][kind]
            sched = Sched(rows, f"annual {s} {kind}")
            # expected (exact) design rows
            if kind == "std":
                start = F(sd - off[s])
                expA = [F(0)] + [start + t for t in st["thr"]]
                expC = [F(0)] + [tax_rp(st, t) for t in st["thr"]]
            else:
                expA = [F(0)] + [F(sd + t, 2) for t in st["thr"]]
                expC = [F(0)] + [tax_rp(st, t) / 2 for t in st["thr"]]
            expD = [0] + st["rate"]
            if len(rows) != 8:
                R.add("annual_struct", status=s, kind=kind, msg=f"{len(rows)} rows")
            for i, r in enumerate(rows):
                # structural identities
                if r["E"] != r["A"]:
                    R.add("annual_struct", status=s, kind=kind, row=i, msg="E != A")
                if i + 1 < len(rows) and r["B"] != rows[i + 1]["A"]:
                    R.add("annual_struct", status=s, kind=kind, row=i, msg="B != next A")
                if i == len(rows) - 1 and r["B"] is not None:
                    R.add("annual_struct", status=s, kind=kind, row=i, msg="top row has B")
                if r["D"] != expD[i]:
                    R.add("annual_rate", status=s, kind=kind, row=i,
                          published=r["D"], expected=expD[i])
                if F(r["A"]) != expA[i]:
                    R.add("annual_threshold", status=s, kind=kind, row=i,
                          published=usd(r["A"]), exact=usd(expA[i]),
                          diff=usd(F(r["A"]) - expA[i]))
                if F(r["C"]) != expC[i]:
                    R.add("annual_base_vs_design", status=s, kind=kind, row=i,
                          published=usd(r["C"]), exact=usd(expC[i]),
                          diff=usd(F(r["C"]) - expC[i]))
                # internal identity: base = tax at bracket start computed from
                # the table's own previous row  (continuity at A_i)
                if i > 0:
                    lim = sched.left_limit(r["A"])
                    J = F(r["C"]) - lim
                    if J != 0:
                        R.add("annual_base_identity", status=s, kind=kind, row=i,
                              A=usd(r["A"]), published_base=usd(r["C"]),
                              cumulative=usd(lim), jump=usd(J))
            out[(s, kind)] = sched
            # the exact design schedule (unrounded thresholds and bases)
            drows = []
            for i in range(8):
                drows.append({"A": expA[i], "B": expA[i + 1] if i < 7 else None,
                              "C": expC[i], "D": expD[i], "E": expA[i]})
            DESIGN[(s, kind)] = Sched(drows, f"design {s} {kind}")
    return out


DESIGN = {}


# --------------------------------------------------------------------------
# Check 3: per-period percentage tables vs annual
# --------------------------------------------------------------------------
def diff_extrema(g, h, pts):
    """Exact sup/inf of g(w)-h(w) over w>=0 for piecewise-linear g,h with all
    kinks/jumps in `pts`; checks both one-sided limits at each point."""
    best_hi, best_lo = None, None
    for p in sorted(set(pts)):
        if p < 0:
            continue
        vals = [(g(p) - h(p), p, "at")]
        if p > 0:
            vals.append((g.left_limit(p) - h.left_limit(p), p, "left-limit"))
        for v in vals:
            if best_hi is None or v[0] > best_hi[0]:
                best_hi = v
            if best_lo is None or v[0] < best_lo[0]:
                best_lo = v
    return best_hi, best_lo


class Shift:
    """w -> f(n*w - off)/n, clamped at zero (annualised automated method)."""

    def __init__(self, f, n, off):
        self.f, self.n, self.off = f, n, F(off)

    def __call__(self, w):
        x = self.n * F(w) - self.off
        return self.f(x) / self.n if x > 0 else F(0)

    def left_limit(self, w):
        x = self.n * F(w) - self.off
        return self.f.left_limit(x) / self.n if x > 0 else F(0)

    def breaks(self):
        return [(b + self.off) / self.n for b in self.f.breaks()]


def exact_cumulative(rows):
    """Exact tax at each published bracket start, accumulated from row 0 using
    the published thresholds and rates (no intermediate rounding)."""
    out = [F(rows[0]["C"])]
    for i in range(1, len(rows)):
        out.append(out[-1] + F(rows[i - 1]["D"], 100) * (rows[i]["A"] - rows[i - 1]["A"]))
    return out


def check_period(d, rp, off, allow, annual, R):
    per = {}
    for P, sts in d["pm20"].items():
        n = N[P]
        for s in STATUSES:
            for kind in ("std", "cb"):
                rows = sts[s][kind]
                g = Sched(rows, f"pm20 {P} {s} {kind}")
                per[("pm20", P, s, kind)] = g
                a = annual[(s, kind)]
                o = off[s] if kind == "std" else 0
                h = Shift(a, n, o)
                for i, r in enumerate(rows):
                    exactA = (DESIGN[(s, kind)].rows[i]["A"] + o) / n if i > 0 else F(0)
                    R.add("pm_threshold_raw", tab="pm20", period=P, status=s, kind=kind,
                          row=i, published=r["A"], exact=exactA)
                    if i > 0:
                        lim = g.left_limit(r["A"])
                        if F(r["C"]) != lim:
                            ec = exact_cumulative(rows)[i]
                            R.add("pm_base_identity", tab="pm20", period=P, status=s,
                                  kind=kind, row=i, A=usd(r["A"]), published_base=usd(r["C"]),
                                  cumulative=usd(lim), jump=usd(F(r["C"]) - lim),
                                  exact_cumulative=usd(ec), is_cent_rounding=(rhu(ec, 1) == r["C"]))
                    if r["D"] != a.rows[i]["D"]:
                        R.add("pm_rate", tab="pm20", period=P, status=s, kind=kind, row=i)
                    if r["E"] != r["A"] or (i + 1 < len(rows) and r["B"] != rows[i + 1]["A"]):
                        R.add("pm_struct", tab="pm20", period=P, status=s, kind=kind, row=i)
                hi, lo = diff_extrema(g, h, g.breaks() + h.breaks())
                R.add("pm_vs_annual", tab="pm20", period=P, n=n, status=s, kind=kind,
                      max_over=hi[0], at_over=hi[1], max_under=lo[0], at_under=lo[1])
    for P, sts in d["pm19"].items():
        n = N[P]
        for s19, s in (("M", "MFJ"), ("S", "S")):
            rows = sts[s19]
            g = Sched(rows, f"pm19 {P} {s19}")
            per[("pm19", P, s19)] = g
            a = annual[(s, "std")]
            h = Shift(a, n, 0)
            for i, r in enumerate(rows):
                exactA = DESIGN[(s, "std")].rows[i]["A"] / n
                R.add("pm_threshold_raw", tab="pm19", period=P, status=s19, kind="std",
                      row=i, published=r["A"], exact=exactA)
                if i > 0:
                    lim = g.left_limit(r["A"])
                    if F(r["C"]) != lim:
                        ec = exact_cumulative(rows)[i]
                        R.add("pm_base_identity", tab="pm19", period=P, status=s19,
                              kind="std", row=i, A=usd(r["A"]), published_base=usd(r["C"]),
                              cumulative=usd(lim), jump=usd(F(r["C"]) - lim),
                              exact_cumulative=usd(ec), is_cent_rounding=(rhu(ec, 1) == r["C"]))
                if r["D"] != a.rows[i]["D"]:
                    R.add("pm_rate", tab="pm19", period=P, status=s19, row=i)
                if r["E"] != r["A"] or (i + 1 < len(rows) and r["B"] != rows[i + 1]["A"]):
                    R.add("pm_struct", tab="pm19", period=P, status=s19, row=i)
            hi, lo = diff_extrema(g, h, g.breaks() + h.breaks())
            R.add("pm_vs_annual", tab="pm19", period=P, n=n, status=s19, kind="std",
                  max_over=hi[0], at_over=hi[1], max_under=lo[0], at_under=lo[1])
    # threshold rounding rule inference
    rules = {
        "nearest $ (half up)": lambda x, P: rhu(x, 100),
        "nearest $0.10 (half up)": lambda x, P: rhu(x, 10),
        "nearest $ ; daily nearest $0.10": lambda x, P: rhu(x, 10 if P == "DAILY" else 100),
        "floor $": lambda x, P: math.floor(x / 100) * 100,
        "ceil $": lambda x, P: math.ceil(x / 100) * 100,
    }
    stats = {}
    for name, fn in rules.items():
        bad = [it for it in R.items["pm_threshold_raw"]
               if fn(it["exact"], it["period"]) != it["published"]]
        stats[name] = len(bad)
    R.summary["pm_threshold_rules"] = stats
    best = min(stats, key=stats.get)
    R.summary["pm_threshold_best_rule"] = best
    for it in R.items["pm_threshold_raw"]:
        if rules[best](it["exact"], it["period"]) != it["published"]:
            R.add("pm_threshold_mismatch", **{k: (usd(v) if k in ("published", "exact") else v)
                                              for k, v in it.items()})
    R.summary["pm_threshold_cells"] = len(R.items["pm_threshold_raw"])
    del R.items["pm_threshold_raw"]
    return per


# --------------------------------------------------------------------------
# Check 1: wage-bracket cells vs percentage method
# --------------------------------------------------------------------------
DAILY_UNIT = [10]


def U(P):
    """Wage-bracket rounding unit: whole dollars; the DAILY tables use dimes
    from 2021 on (inferred per edition, see infer_daily_unit)."""
    return DAILY_UNIT[0] if P == "DAILY" else 100


def pre(P, x):
    """Optional pre-rounding to $0.10 for DAILY tables (double rounding)."""
    return rhu(x, 10) if P == "DAILY" else x


def infer_daily_unit(d, off, R):
    best = None
    for unit in (10, 100):
        bad = 0
        for r in d["wb20"].get("DAILY", []):
            m = F(r["lo"] + r["hi"], 2)
            for s in STATUSES:
                for k in ("std", "cb"):
                    o = off[s] if k == "std" else 0
                    if rhu(Shift(DESIGN[(s, k)], 260, o)(m), unit) != r[f"{s}_{k}"]:
                        bad += 1
        if best is None or bad < best[1]:
            best = (unit, bad)
    DAILY_UNIT[0] = best[0]
    R.summary["daily_wage_bracket_rounding_unit"] = usd(best[0])


def check_wb(d, rp, off, allow, annual, per, R):
    infer_daily_unit(d, off, R)
    rules20 = {
        "R1 period table (sec.4) at midpoint, round $ (daily $0.10)": lambda P, s, k, m: rhu(per[("pm20", P, s, k)](m), U(P)),
        "R2 annualised (sec.1) at midpoint, round $ (daily $0.10)": lambda P, s, k, m: rhu(Shift(annual[(s, k)], N[P], off[s] if k == "std" else 0)(m), U(P)),
        "R3 annualised exact design schedule at midpoint, round $ (daily $0.10)": lambda P, s, k, m: rhu(Shift(DESIGN[(s, k)], N[P], off[s] if k == "std" else 0)(m), U(P)),
        "R5 as R3 but DAILY double-rounded ($0.10 then $)": lambda P, s, k, m: rhu(pre(P, Shift(DESIGN[(s, k)], N[P], off[s] if k == "std" else 0)(m)), U(P)),
        "R3 period table at lower end, round $": lambda P, s, k, m_lo: None,
    }
    del rules20["R3 period table at lower end, round $"]
    cells = []
    for P, rows in d["wb20"].items():
        for r in rows:
            m = F(r["lo"] + r["hi"], 2)
            for s in STATUSES:
                for k in ("std", "cb"):
                    cells.append((P, s, k, r, m, r[f"{s}_{k}"]))
    stats = {}
    for name, fn in rules20.items():
        stats[name] = sum(1 for P, s, k, r, m, v in cells if fn(P, s, k, m) != v)
    R.summary["wb20_cells"] = len(cells)
    R.summary["wb20_rules"] = stats
    R.summary["wb20_best_rule"] = min(stats, key=stats.get)
    # Mismatches are always reported against the PUBLISHED Section 1 schedule
    # (rule R2), i.e. what an employer comparing the two methods would see.
    best = [k for k in rules20 if k.startswith("R2")][0]
    # how tightly is the rule pinned down?  distance of exact value to the
    # nearest rounding boundary (k+1/2)*unit; ties would make half-up vs
    # half-even matter.
    ties, margin = 0, None
    for P, s, k, r, m, v in cells:
        x = Shift(annual[(s, k)], N[P], off[s] if k == "std" else 0)(m) / U(P)
        dist = abs(x - math.floor(x) - F(1, 2))
        if dist == 0:
            ties += 1
        elif x > 0 and (margin is None or dist * U(P) < margin[0]):
            margin = (dist * U(P), P, s, k, usd(r["lo"]))
    R.summary["wb20_exact_ties"] = ties
    R.summary["wb20_min_margin_to_rounding_boundary"] = (usd(margin[0]),) + margin[1:]
    for P, s, k, r, m, v in cells:
        e = rules20[best](P, s, k, m)
        if e != v:
            g = per[("pm20", P, s, k)]
            o = off[s] if k == "std" else 0
            R.add("wb20_mismatch", period=P, status=s, kind=k, lo=usd(r["lo"]),
                  hi=usd(r["hi"]), page=r["page"], published=usd(v), recomputed=usd(e),
                  midpoint=usd(m),
                  sec1_published_at_midpoint=usd(Shift(annual[(s, k)], N[P], o)(m)),
                  design_exact_at_midpoint=usd(Shift(DESIGN[(s, k)], N[P], o)(m)),
                  sec4_period_table_at_midpoint=usd(g(m)))
    # wb19
    def allow_tab(P):
        return F(d["allow"][P]) if d["allow"] else F(rhu(F(allow, N[P]), 100))
    rules19 = {
        "R1 sec.5 period table at midpoint - k*Table7 allowance, round $":
            lambda P, s19, s, k, m: rhu(per[("pm19", P, s19)](m - k * allow_tab(P)), U(P)),
        "R2 sec.5 period table at midpoint - k*exact allowance, round $":
            lambda P, s19, s, k, m: rhu(per[("pm19", P, s19)](m - k * F(allow, N[P])), U(P)),
        "R3 annualised (sec.1) at midpoint, round $":
            lambda P, s19, s, k, m: rhu(Shift(annual[(s, "std")], N[P], k * allow)(m), U(P)),
        "R4 annualised exact design schedule at midpoint, round $":
            lambda P, s19, s, k, m: rhu(Shift(DESIGN[(s, "std")], N[P], k * allow)(m), U(P)),
        "R5 as R4 but DAILY double-rounded ($0.10 then $)":
            lambda P, s19, s, k, m: rhu(pre(P, Shift(DESIGN[(s, "std")], N[P], k * allow)(m)), U(P)),
    }
    cells = []
    for P, sts in d["wb19"].items():
        for s19, s in (("M", "MFJ"), ("S", "S")):
            for r in sts[s19]:
                m = F(r["lo"] + r["hi"], 2)
                for k, v in enumerate(r["w"]):
                    cells.append((P, s19, s, k, r, m, v))
    stats = {name: sum(1 for P, s19, s, k, r, m, v in cells if fn(P, s19, s, k, m) != v)
             for name, fn in rules19.items()}
    R.summary["wb19_cells"] = len(cells)
    R.summary["wb19_rules"] = stats
    R.summary["wb19_best_rule"] = min(stats, key=stats.get)
    best = [k for k in rules19 if k.startswith("R3")][0]
    ties, margin = 0, None
    for P, s19, s, k, r, m, v in cells:
        x = Shift(annual[(s, "std")], N[P], k * allow)(m) / U(P)
        dist = abs(x - math.floor(x) - F(1, 2))
        if dist == 0:
            ties += 1
        elif x > 0 and (margin is None or dist * U(P) < margin[0]):
            margin = (dist * U(P), P, s19, k, usd(r["lo"]))
    R.summary["wb19_exact_ties"] = ties
    R.summary["wb19_min_margin_to_rounding_boundary"] = (usd(margin[0]),) + margin[1:]
    for P, s19, s, k, r, m, v in cells:
        e = rules19[best](P, s19, s, k, m)
        if e != v:
            R.add("wb19_mismatch", period=P, status=s19, allowances=k, lo=usd(r["lo"]),
                  hi=usd(r["hi"]), page=r["page"], published=usd(v), recomputed=usd(e),
                  sec5_period_table=usd(per[("pm19", P, s19)](m - k * allow_tab(P))),
                  sec1_published_annualised=usd(Shift(annual[(s, "std")], N[P], k * allow)(m)),
                  design_exact_annualised=usd(Shift(DESIGN[(s, "std")], N[P], k * allow)(m)))


# --------------------------------------------------------------------------
# Method-choice gap (wage bracket vs percentage vs automated)
# --------------------------------------------------------------------------
def method_gap(d, off, allow, annual, per, R):
    res = []
    for P, rows in d["wb20"].items():
        n = N[P]
        for s in STATUSES:
            for k in ("std", "cb"):
                auto = Shift(annual[(s, k)], n, off[s] if k == "std" else 0)
                man = per[("pm20", P, s, k)]
                bps = sorted(set(auto.breaks() + man.breaks()))
                best = {"wb-auto": [None, None], "wb-man": [None, None], "man-auto": [None, None]}
                for r in rows:
                    lo, hi = r["lo"], r["hi"]
                    pts = {lo, hi - 1}
                    for b in bps:
                        if lo < b < hi:
                            c = math.ceil(b)
                            pts.update({c, c - 1})
                    wb = F(r[f"{s}_{k}"])
                    for w in pts:
                        if not (lo <= w < hi):
                            continue
                        for key, v in (("wb-auto", wb - auto(w)), ("wb-man", wb - man(w)),
                                       ("man-auto", man(w) - auto(w))):
                            b = best[key]
                            if b[0] is None or v > b[0][0]:
                                b[0] = (v, w)
                            if b[1] is None or v < b[1][0]:
                                b[1] = (v, w)
                res.append({"period": P, "n": n, "status": s, "kind": k,
                            "cover_to": usd(rows[-1]["hi"]),
                            **{f"{key}_max": (usd(b[0][0]), usd(b[0][1]), usd(n * b[0][0])) for key, b in best.items()},
                            **{f"{key}_min": (usd(b[1][0]), usd(b[1][1]), usd(n * b[1][0])) for key, b in best.items()},
                            "_raw": {key: (b[0][0], b[1][0]) for key, b in best.items()}})
    R.items["method_gap"] = res
    # global extremes
    g = {}
    for key in ("wb-auto", "wb-man", "man-auto"):
        mx = max(res, key=lambda r: r["_raw"][key][0])
        mn = min(res, key=lambda r: r["_raw"][key][1])
        mxa = max(res, key=lambda r: r["n"] * r["_raw"][key][0])
        mna = min(res, key=lambda r: r["n"] * r["_raw"][key][1])
        g[key] = {"max_per_period": (mx["period"], mx["status"], mx["kind"], mx[f"{key}_max"]),
                  "min_per_period": (mn["period"], mn["status"], mn["kind"], mn[f"{key}_min"]),
                  "max_annualised": (mxa["period"], mxa["status"], mxa["kind"], mxa[f"{key}_max"]),
                  "min_annualised": (mna["period"], mna["status"], mna["kind"], mna[f"{key}_min"])}
    R.summary["method_gap_extremes"] = g
    # Section 3 (2019-or-earlier Forms W-4) vs Section 1 with allowances
    best = [None, None]
    for P, sts in d["wb19"].items():
        n = N[P]
        for s19, s in (("M", "MFJ"), ("S", "S")):
            rows = sts[s19]
            for k in range(11):
                auto = Shift(annual[(s, "std")], n, k * allow)
                bps = auto.breaks()
                for r in rows:
                    lo, hi = r["lo"], r["hi"]
                    pts = {lo, hi - 1}
                    for b in bps:
                        if lo < b < hi:
                            c = math.ceil(b)
                            pts.update({c, c - 1})
                    for w in pts:
                        if not (lo <= w < hi):
                            continue
                        v = F(r["w"][k]) - auto(w)
                        rec = (v, n * v, P, s19, k, w)
                        if best[0] is None or v > best[0][0]:
                            best[0] = rec
                        if best[1] is None or v < best[1][0]:
                            best[1] = rec
    R.summary["method_gap19_extremes"] = [
        {"per_period": usd(b[0]), "annualised": usd(b[1]), "period": b[2], "status": b[3],
         "allowances": b[4], "wage": usd(b[5])} for b in best]
    for r in res:
        del r["_raw"]


# --------------------------------------------------------------------------
# Check 4: pathologies
# --------------------------------------------------------------------------
def pathologies(d, R):
    worst = None
    cnt = Counter()
    for P, rows in d["wb20"].items():
        for i in range(len(rows)):
            r = rows[i]
            if i == 0 and r["lo"] != 0:
                R.add("wb_gap", table=f"wb20 {P}", msg="does not start at 0")
            if i + 1 < len(rows) and rows[i + 1]["lo"] != r["hi"]:
                R.add("wb_gap", table=f"wb20 {P}", at=usd(r["hi"]), next=usd(rows[i + 1]["lo"]))
            for s in STATUSES:
                for k in ("std", "cb"):
                    key = f"{s}_{k}"
                    if i + 1 < len(rows):
                        dv = rows[i + 1][key] - r[key]
                        if dv < 0:
                            R.add("wb_nonmonotone", table=f"wb20 {P} {key}", at=usd(r["hi"]))
                        if dv > rows[i + 1]["hi"] - rows[i + 1]["lo"] and False:
                            pass
                        if dv > r["hi"] - r["lo"]:
                            R.add("wb_row_netpay_drop", table=f"wb20 {P} {key}", at=usd(r["hi"]),
                                  jump=usd(dv), width=usd(r["hi"] - r["lo"]))
                        if dv > 1:
                            cnt["boundaries_with_netpay_drop_on_1c_raise"] += 1
                            loss = dv - 1
                            if worst is None or loss > worst[0]:
                                worst = (loss, f"wb20 {P} {key}", r["hi"], dv)
                        cnt["boundaries"] += 1
    for P, sts in d["wb19"].items():
        for s19, rows in sts.items():
            for i in range(len(rows)):
                r = rows[i]
                if i + 1 < len(rows) and rows[i + 1]["lo"] != r["hi"]:
                    R.add("wb_gap", table=f"wb19 {P} {s19}", at=usd(r["hi"]), next=usd(rows[i + 1]["lo"]))
                if i == 0 and r["lo"] != 0:
                    R.add("wb_gap", table=f"wb19 {P} {s19}", msg="does not start at 0")
                for k in range(11):
                    if i + 1 < len(rows):
                        dv = rows[i + 1]["w"][k] - r["w"][k]
                        if dv < 0:
                            R.add("wb_nonmonotone", table=f"wb19 {P} {s19} k={k}", at=usd(r["hi"]))
                        if dv > r["hi"] - r["lo"]:
                            R.add("wb_row_netpay_drop", table=f"wb19 {P} {s19} k={k}", at=usd(r["hi"]))
                        if dv > 1:
                            cnt["boundaries_with_netpay_drop_on_1c_raise"] += 1
                            loss = dv - 1
                            if worst is None or loss > worst[0]:
                                worst = (loss, f"wb19 {P} {s19} k={k}", r["hi"], dv)
                        cnt["boundaries"] += 1
                    if k + 1 < 11 and r["w"][k + 1] > r["w"][k]:
                        R.add("wb_allowance_nonmonotone", table=f"wb19 {P} {s19}", lo=usd(r["lo"]), k=k)
    R.summary["wb_step_stats"] = dict(cnt)
    if worst:
        R.summary["wb_worst_1c_raise_netpay_loss"] = {
            "table": worst[1], "boundary": usd(worst[2]), "withholding_jump": usd(worst[3]),
            "net_pay_loss": usd(worst[0])}


def auto_witnesses(annual, off, R):
    """Cent-level witnesses for jumps in the annual automated schedules: wages w
    (per period, integer cents) where a 1-cent raise lowers withholding, or
    lowers net pay by more than a step-function artefact (withholding rounded
    to the cent, half up)."""
    for it in list(R.items.get("annual_base_identity", [])):
        s, kind = it["status"], it["kind"]
        f = annual[(s, kind)]
        A = F(f.rows[it["row"]]["A"])
        o = off[s] if kind == "std" else 0
        for P, n in N.items():
            # wages w with n*w - o just below / at A
            w1 = math.ceil((A + o) / n) - 1
            for w in (w1 - 1, w1, w1 + 1):
                h = Shift(f, n, o)
                a0, a1 = h(w), h(w + 1)
                c0, c1 = rhu(a0, 1), rhu(a1, 1)
                if c1 < c0 or (w + 1 - c1) < (w - c0):
                    R.add("auto_witness", status=s, kind=kind, period=P, wage=usd(w),
                          wage_plus_1c=usd(w + 1), withholding=usd(c0), withholding_next=usd(c1),
                          exact=(usd(a0), usd(a1)), net_change=usd((w + 1 - c1) - (w - c0)))


def run(year):
    d, rp, off, allow = load(year)
    R = Report()
    R.summary["year"] = year
    R.summary["design"] = {"line1g": {k: usd(v) for k, v in off.items()}, "allowance": usd(allow),
                           "SD": {k: usd(v) for k, v in rp["SD"].items()}, "revproc": rp["source"]}
    annual = check_annual(d, rp, off, R)
    per = check_period(d, rp, off, allow, annual, R)
    check_wb(d, rp, off, allow, annual, per, R)
    method_gap(d, off, allow, annual, per, R)
    pathologies(d, R)
    auto_witnesses(annual, off, R)
    # pm vs annual summary
    pva = R.items.pop("pm_vs_annual")
    R.items["pm_vs_annual"] = [
        {**x, "max_over": usd(x["max_over"]), "at_over": usd(x["at_over"]),
         "max_under": usd(x["max_under"]), "at_under": usd(x["at_under"]),
         "annualised_over": usd(x["n"] * x["max_over"]), "annualised_under": usd(x["n"] * x["max_under"])}
        for x in pva]
    big = max(pva, key=lambda x: max(abs(x["max_over"]), abs(x["max_under"])))
    R.summary["pm_vs_annual_max"] = {"tab": big["tab"], "period": big["period"], "status": big["status"],
                                     "kind": big["kind"], "over": usd(big["max_over"]),
                                     "under": usd(big["max_under"])}
    # NRA tables
    sd_s = rp["SD"]["S"]
    nra = []
    for t, annual_amt in (("T1", sd_s - allow), ("T2", sd_s)):
        for P, v in d["nra"].get(t, {}).items():
            key = {"Semiannually": "SEMIANNUAL", "Annually": "ANNUAL"}.get(P, P.upper())
            ex = F(annual_amt, N[key])
            nra.append({"table": t, "period": P, "published": usd(v), "exact": usd(ex),
                        "nearest_dime": rhu(ex, 10) == v})
    R.items["nra"] = nra
    R.summary["nra_all_nearest_dime"] = all(x["nearest_dime"] for x in nra)
    if d["allow"]:
        R.summary["table7_allowance_all_nearest_dollar"] = all(
            rhu(F(allow, N[P]), 100) == v for P, v in d["allow"].items())
    pb = R.items.get("pm_base_identity", [])
    R.summary["pm_base_identity_not_cent_rounding"] = [x for x in pb if not x["is_cent_rounding"]]
    R.summary["counts"] = {k: len(v) for k, v in R.items.items()}
    return R


def main():
    year = int(sys.argv[1])
    R = run(year)
    out = {"summary": R.summary, "items": R.items}
    path = sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--json" else f"{ROOT}/data/audit{year}.json"
    json.dump(out, open(path, "w"), indent=1, default=lambda o: usd(o) if isinstance(o, F) else str(o))
    print(json.dumps(R.summary, indent=1, default=str))


if __name__ == "__main__":
    main()
