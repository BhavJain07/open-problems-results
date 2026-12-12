"""Worst-case statutory completion dates per state and year.

Usage: python -I src/solve.py [STATE ...]
Reads data/states/*.json; writes out/results.json and prints a summary.

Constraint system (days after election day E = 0), one integer t_e per event e:
    t_e >= t_p                for every predecessor p in after(e)          (dependency)
    t_e <= D_e(t_anchor(e))   the statutory deadline, a monotone function of the anchor's date
D_e covers calendar offsets, business-day offsets (state holidays), absolute dates and federal dates.

Two readings of the statutes:
  G ("provision by provision"): latest_G(e) = max(D_e(latest_G(anchor)), max_p latest_G(p)).
      This is how late each step can lawfully happen, judged by its own deadline and the
      steps before it.  If D_e(...) < max_p latest_G(p), the statute fixes a deadline that
      can fall before an event it depends on: a DEPENDENCY CONFLICT.
  L ("all constraints at once"): the greatest solution of the whole system (greatest fixpoint).
      Later deadlines (e.g. a presidential cap) compress the earlier windows.  L is the latest
      schedule in which no provision is violated; it differs from G exactly when there are conflicts.
Two court scenarios: MIN = steps with no statutory deadline take 0 extra days ("courts instant");
MAX = such steps are unbounded.

Thresholds (3 U.S.C. 5, 7): certificate path (the terminal event and everything it waits for,
and administrative steps) vs. T1 = E+36; litigation not on the certificate path vs. T2 = E+41
(relief must be granted before the electors meet).
Classes per level:
  ALWAYS      G-MAX within threshold
  COURTS      G-MIN within, G-MAX beyond (needs courts faster than the statutory maximum / no limit)
  CONFLICT    G-MIN beyond but L-MIN within (feasible only if a later cap overrides earlier windows)
  INFEASIBLE  L-MIN beyond: even reading every provision together and with instant courts,
              finite statutory periods run past the federal date.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edcal as C  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YEARS = [2028, 2032, 2036]
INF = math.inf
LITIGATION_WORDS = ("contest", "appeal", "judicial", "court", "answer", "hearing", "trial",
                    "supreme", "circuit", "original_action", "petition_review")
RANK = {"ALWAYS": 0, "COURTS": 1, "CONFLICT": 2, "INFEASIBLE?": 3, "INFEASIBLE": 4}


def load_states(codes=None):
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "states", "*.json"))):
        st = os.path.basename(f)[:-5]
        if codes and st not in codes:
            continue
        with open(f) as fh:
            out[st] = json.load(fh)
    return out


class Cal:
    """Year- and state-specific calendar: converts statutory deadline specs to day functions."""

    def __init__(self, S, year, roll=False):
        self.year = year
        self.F = C.federal(year)
        self.E = self.F["E"]
        hols = S.get("holidays") or []
        self.default_holidays = not hols
        self.H = C.holiday_set(hols or C.DEFAULT_HOLIDAYS, year)
        tc = S.get("time_computation") or {}
        self.roll = roll and tc.get("weekend_holiday_rollover") == "next_business_day" \
            and tc.get("applies_to_election_code") in (True, "true", "yes")

    def day(self, d):
        return (d - self.E).days

    def date(self, k):
        return None if k == INF else self.E + dt.timedelta(days=int(k))

    def fed(self, rule):
        r = rule.lower()
        mm = re.match(r"(\d+) days? before (the )?electors? meet", r)
        if mm:
            return self.day(self.F["meet"]) - int(mm.group(1))
        if "6 days" in r or "six days" in r or "certificate" in r:
            return self.day(self.F["cert_deadline"])
        if "day before" in r or "prior to" in r:
            return self.day(self.F["relief_deadline"])
        if "meet" in r:
            return self.day(self.F["meet"])
        if "joint" in r or "january 6" in r:
            return self.day(self.F["joint_session"])
        raise ValueError("federal rule? %r" % r)

    def D(self, dl, anchor_day, preds_max, scenario):
        """Upper bound for the event given its anchor's day (INF = unbounded)."""
        t = dl.get("type")
        if t == "offset":
            if anchor_day == INF:
                return INF
            n = int(dl["n"])
            unit = dl.get("unit", "calendar")
            bd = self.date(anchor_day)
            if dl.get("semantics") == "before_anchor":
                d = C.sub_business(bd, n, self.H) if unit == "business" else bd - dt.timedelta(n)
            else:
                d = C.add_business(bd, n, self.H) if unit == "business" else bd + dt.timedelta(n)
                if self.roll and unit == "calendar":
                    d = C.roll_forward(d, self.H)
            return self.day(d)
        if t == "absolute":
            d = C.parse_day_rule(dl["rule"], self.year, self.E)
            if self.roll:
                d = C.roll_forward(d, self.H)
            return self.day(d)
        if t == "federal":
            return self.fed(dl["rule"])
        if t == "none":
            return preds_max if scenario == "MIN" else INF
        if t == "min_of":
            return min(self.D(o, anchor_day, preds_max, scenario) for o in dl["options"])
        if t == "max_of":
            return max(self.D(o, anchor_day, preds_max, scenario) for o in dl["options"])
        raise ValueError("deadline type? %r" % t)


def anchors_of(dl):
    out = set()
    if dl.get("type") == "offset":
        out.add(dl.get("anchor", "E"))
    for o in dl.get("options", []):
        out |= anchors_of(o)
    return out


def anchor_of(e):
    a = anchors_of(e["deadline"])
    a.discard("E")
    assert len(a) <= 1, ("multiple anchors", e["id"], a)
    return a.pop() if a else "E"


def preds_of(e):
    return [p for p in (e.get("after") or []) if p not in ("E", e["id"])]


def lbs_of(e):
    """Lower bounds t_e >= t_p + k: predecessors (k = 0) and 'not_before' minimum delays (calendar)."""
    out = [(p, 0) for p in preds_of(e)]
    for nb in e.get("not_before") or []:
        if nb.get("anchor", "E") != "E":
            out.append((nb["anchor"], int(nb["n"])))
    return out


def lb_E(e):
    """Lower bound relative to E itself (not_before with anchor E), or None."""
    v = [int(nb["n"]) for nb in (e.get("not_before") or []) if nb.get("anchor", "E") == "E"]
    return max(v) if v else None


def topo(S):
    ev = {e["id"]: e for e in S["events"]}
    order, mark = [], {}

    def visit(i):
        if mark.get(i) == 2:
            return
        if mark.get(i) == 1:
            raise ValueError("cycle at %s in %s" % (i, S["state"]))
        mark[i] = 1
        e = ev[i]
        for p in [q for q, _ in lbs_of(e)] + ([anchor_of(e)] if anchor_of(e) != "E" else []):
            if p not in ev:
                raise KeyError("%s: unknown event %r (referenced by %s)" % (S["state"], p, i))
            visit(p)
        mark[i] = 2
        order.append(i)

    for i in ev:
        visit(i)
    return ev, order


def solve_G(S, cal, scenario):
    ev, order = topo(S)
    t, conflicts = {"E": 0}, []
    for i in order:
        e = ev[i]
        lbs = lbs_of(e) + ([("E", lb_E(e))] if lb_E(e) is not None else [])
        pm = max([t[p] + k for p, k in lbs] + [-INF])
        a = anchor_of(e)
        d = cal.D(e["deadline"], t[a] if a != "E" else 0, max(pm, 0), scenario)
        if lbs and d < pm:
            worst, wk = max(lbs, key=lambda pk: t[pk[0]] + pk[1])
            conflicts.append({"event": i, "deadline_day": d, "pred": worst, "pred_day": t[worst],
                              "min_delay": wk, "lower_bound": pm})
        t[i] = max(d, pm)
    return t, conflicts


def solve_L(S, cal, scenario, start):
    """Greatest fixpoint of the full constraint system, iterating downward from the G solution."""
    ev, order = topo(S)
    t = dict(start)
    for _ in range(10000):
        changed = False
        for i in order:
            e = ev[i]
            a = anchor_of(e)
            pm = max([t[p] + k for p, k in lbs_of(e)] + [0] + ([lb_E(e)] if lb_E(e) is not None else []))
            ub = cal.D(e["deadline"], t[a] if a != "E" else 0, pm, scenario)
            if ub < t[i]:
                t[i] = ub
                changed = True
            for p, k in lbs_of(e):
                if t[p] > t[i] - k:
                    t[p] = t[i] - k
                    changed = True
        if not changed:
            break
    unsat = [i for i in order if t[i] < (lb_E(ev[i]) if lb_E(ev[i]) is not None else -10 ** 6)]
    return t, unsat


def ancestors(S, target):
    ev = {e["id"]: e for e in S["events"]}
    seen, stack = set(), [target]
    while stack:
        x = stack.pop()
        e = ev.get(x)
        if not e:
            continue
        for p in [q for q, _ in lbs_of(e)] + [anchor_of(e)]:
            if p != "E" and p not in seen:
                seen.add(p)
                stack.append(p)
    return seen


def is_litigation(e):
    s = (e["id"] + " " + e.get("label", "")).lower()
    return e.get("kind") == "court" or (e.get("kind") == "party" and any(w in s for w in LITIGATION_WORDS))


def threshold_for(e, cert_path, T):
    ft = e.get("federal_threshold")
    if ft:
        return {"cert": T["T1"], "relief": T["T2"], "meet": T["T3"], "none": INF}[ft]
    if e["id"] == "electors_meet":
        return INF
    if "supersed" in e["id"] or "revised_cert" in e["id"]:
        return T["T3"]
    if e["id"] in cert_path:
        return T["T1"]
    return T["T2"] if is_litigation(e) else T["T1"]


def critical_path(S, cal, scenario, t, i):
    """Events that determine t[i]: follow the anchor when the event's own deadline binds,
    otherwise the latest predecessor."""
    ev = {e["id"]: e for e in S["events"]}
    path = []
    while i != "E" and i not in path:
        path.append(i)
        e = ev[i]
        a = anchor_of(e)
        lbs = lbs_of(e)
        pm = max([t[p] + k for p, k in lbs] + [-INF])
        d = cal.D(e["deadline"], t[a] if a != "E" else 0, max(pm, 0), scenario)
        if lbs and pm >= d and t[i] == pm:
            i = max(lbs, key=lambda pk: t[pk[0]] + pk[1])[0]
        elif e["deadline"].get("type") == "none":
            i = max(lbs, key=lambda pk: t[pk[0]] + pk[1])[0] if lbs else "E"
        else:
            i = a
    return path


def state_law_only(S):
    """Copy of S in which deadlines resting only on federal law are removed (type none)."""
    S2 = json.loads(json.dumps(S))
    for e in S2["events"]:
        if e.get("federal_only"):
            e["deadline"] = {"type": "none", "semantics": "federal deadline only (3 U.S.C. 5); no state-law deadline"}
            e["verified"] = True
    return S2


def analyse(S, year, roll=False):
    S = state_law_only(S)
    term = S.get("terminal", "governor_certificate")
    cert_path = ancestors(S, term) | {term}
    cal = Cal(S, year, roll)
    F = cal.F
    T = {"T1": cal.day(F["cert_deadline"]), "T2": cal.day(F["relief_deadline"]), "T3": cal.day(F["meet"])}
    ev = {e["id"]: e for e in S["events"]}
    res = {"year": year, "E": str(F["E"]), **T, "cert_deadline": str(F["cert_deadline"]),
           "relief_deadline": str(F["relief_deadline"]), "meet": str(F["meet"]),
           "default_holidays": cal.default_holidays, "roll_applied": cal.roll,
           "holidays": {str(k): v for k, v in sorted(cal.H.items())}}
    sol = {}
    for sc in ("MIN", "MAX"):
        g, conf = solve_G(S, cal, sc)
        l, unsat = solve_L(S, cal, sc, g)
        for name, t in (("G", g), ("L", l)):
            over = []
            for i, e in ev.items():
                thr = threshold_for(e, cert_path, T)
                if t[i] > thr:
                    path = critical_path(S, cal, sc, t, i)
                    over.append({"event": i, "day": t[i], "date": None if t[i] == INF else str(cal.date(t[i])),
                                 "threshold": thr, "kind": e.get("kind"), "cert_path": i in cert_path,
                                 "path": path,
                                 "path_verified": all(ev[j].get("verified", False) or ev[j]["deadline"].get("type") == "none" for j in path)})
            sol[name + "-" + sc] = {
                "t": {i: (None if v == INF else v) for i, v in t.items()},
                "terminal": None if t[term] == INF else t[term],
                "resolution": None if max(t.values()) == INF else max(t.values()),
                "over": over}
        sol["G-" + sc]["conflicts"] = conf
        if sc == "MAX":
            roots = []
            for i, e in ev.items():
                if g[i] == INF and all(g[p] != INF for p, _ in lbs_of(e)) and \
                        (anchor_of(e) == "E" or g[anchor_of(e)] != INF):
                    roots.append({"event": i, "kind": e.get("kind"),
                                  "threshold": threshold_for(e, cert_path, T)})
            sol["G-MAX"]["unbounded_roots"] = roots
        sol["L-" + sc]["unsat"] = unsat
    res["sol"] = sol

    def cls(level):
        def bad(key):
            return [o for o in sol[key]["over"] if (o["threshold"] == T["T1"]) == (level == "cert")]
        if bad("L-MIN"):
            return "INFEASIBLE" if any(o["path_verified"] for o in bad("L-MIN")) else "INFEASIBLE?"
        if bad("G-MIN"):
            return "CONFLICT"
        if bad("G-MAX"):
            return "COURTS"
        return "ALWAYS"
    res["class_cert"] = cls("cert")
    res["class_litigation"] = cls("lit")
    res["class"] = max(res["class_cert"], res["class_litigation"], key=RANK.get)
    return res


def main(argv):
    states = load_states(argv[1:] or None)
    allres = {}
    for st, S in states.items():
        allres[st] = {"coverage": S.get("coverage"), "years": {}}
        for y in YEARS:
            allres[st]["years"][y] = {"strict": analyse(S, y, roll=False),
                                      "roll": analyse(S, y, roll=True)}
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    with open(os.path.join(ROOT, "out", "results.json"), "w") as fh:
        json.dump(allres, fh, indent=1, default=str)
    for st, r in allres.items():
        cells = []
        for y in YEARS:
            a = r["years"][y]["strict"]
            s = a["sol"]
            cells.append("%d cert=%s lit=%s [G-MIN term %s res %s | L-MIN term %s res %s | G-MAX res %s]" % (
                y, a["class_cert"], a["class_litigation"], s["G-MIN"]["terminal"], s["G-MIN"]["resolution"],
                s["L-MIN"]["terminal"], s["L-MIN"]["resolution"], s["G-MAX"]["resolution"]))
        print(st, r["coverage"])
        for c in cells:
            print("   ", c)
        a = r["years"][YEARS[0]]["strict"]["sol"]
        for o in a["L-MIN"]["over"]:
            print("      L-MIN over:", o)
        for c in a["G-MIN"]["conflicts"]:
            print("      conflict:", c)


if __name__ == "__main__":
    main(sys.argv)


def primary_conflicts(S, cal, scenario="MIN"):
    """Dependency conflicts that persist when all constraints of the conflicted event's ancestors
    hold simultaneously.  For each, the witness schedule is the greatest solution of the ancestors'
    subsystem (other events keep their G values).  Returns list of (conflict, witness)."""
    g, conf = solve_G(S, cal, scenario)
    out = []
    for c in conf:
        anc = ancestors(S, c["event"])
        sub = dict(S)
        sub["events"] = [e for e in S["events"] if e["id"] in anc]
        if sub["events"]:
            l, unsat = solve_L(sub, cal, scenario, {k: v for k, v in g.items() if k in anc or k == "E"})
            if unsat:
                continue
        else:
            l = {"E": 0}
        w = dict(g)
        w.update(l)
        e = {x["id"]: x for x in S["events"]}[c["event"]]
        a = anchor_of(e)
        d = cal.D(e["deadline"], w[a] if a != "E" else 0, 0, scenario)
        lbs = lbs_of(e) + ([("E", lb_E(e))] if lb_E(e) is not None else [])
        best = max(lbs, key=lambda pk: w[pk[0]] + pk[1])
        if d < w[best[0]] + best[1]:
            c2 = dict(c, deadline_day=d, pred=best[0], pred_day=w[best[0]], min_delay=best[1],
                      lower_bound=w[best[0]] + best[1])
            out.append((c2, w))
    return out
