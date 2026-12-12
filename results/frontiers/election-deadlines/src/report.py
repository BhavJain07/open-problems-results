"""Tables for RESULT.md and the paper from out/results.json (run solve.py first).

Writes out/summary.md, out/year_effects.md, paper/table_states.tex, paper/table_sweep.tex.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YEARS = ["2028", "2032", "2036"]
SHORT = {"ALWAYS": "A", "COURTS": "C", "CONFLICT": "K", "INFEASIBLE": "I", "INFEASIBLE?": "I?"}


def fmt(v):
    return "unb." if v is None else "E+%d" % v


def main():
    R = json.load(open(os.path.join(ROOT, "out", "results.json")))
    full = sorted(s for s in R if R[s]["coverage"] == "full")
    sweep = sorted(s for s in R if R[s]["coverage"] != "full")
    md = ["| State | Cov. | Certificate level 2028/32/36 | Litigation level 2028/32/36 | Latest cert. path (G-MIN / L-MIN) | Latest step, courts instant (G-MIN) | Overrun steps (L-MIN, 2028) | Conflicts | Steps without statutory limit |",
          "|---|---|---|---|---|---|---|---|---|"]
    tex_rows = {"full": [], "sweep": []}
    for st in full + sweep:
        r = R[st]["years"]
        cc = "/".join(SHORT[r[y]["strict"]["class_cert"]] for y in YEARS)
        lc = "/".join(SHORT[r[y]["strict"]["class_litigation"]] for y in YEARS)
        a = r["2028"]["strict"]["sol"]
        cert = "%s / %s" % (fmt(a["G-MIN"]["terminal"]), fmt(a["L-MIN"]["terminal"]))
        res = fmt(a["G-MIN"]["resolution"])
        over = ", ".join(sorted({o["event"] for o in a["L-MIN"]["over"]})) or "-"
        conf = len(a["G-MIN"]["conflicts"])
        roots = ", ".join("%s(%s)" % (o["event"], o["kind"]) for o in a["G-MAX"].get("unbounded_roots", []))
        md.append("| %s | %s | %s | %s | %s | %s | %s | %d | %s |" % (st, R[st]["coverage"], cc, lc, cert, res, over, conf, roots or "-"))
        tex_rows["full" if st in full else "sweep"].append(
            "%s & %s & %s & %s & %s & %d\\\\" % (st, cc, lc, cert.replace("E+", "$E{+}$").replace("unb.", "unb."),
                                               res.replace("E+", "$E{+}$"), conf))
    open(os.path.join(ROOT, "out", "summary.md"), "w").write("\n".join(md) + "\n")
    for k in ("full", "sweep"):
        open(os.path.join(ROOT, "paper", "table_%s.tex" % k), "w").write("\n".join(tex_rows[k]) + "\n")

    # year effects: any difference in G-MIN / L-MIN day values between years, strict and roll variants
    ye = ["| State | Variant | Event | 2028 | 2032 | 2036 |", "|---|---|---|---|---|---|"]
    for st in full + sweep:
        for var in ("strict", "roll"):
            t = {y: R[st]["years"][y][var]["sol"]["G-MIN"]["t"] for y in YEARS}
            for ev in t["2028"]:
                vals = [t[y].get(ev) for y in YEARS]
                if len(set(vals)) > 1:
                    ye.append("| %s | %s | %s | %s |" % (st, var, ev, " | ".join(fmt(v) for v in vals)))
    open(os.path.join(ROOT, "out", "year_effects.md"), "w").write("\n".join(ye) + "\n")
    print("\n".join(md))
    print()
    print("year effects rows:", len(ye) - 2)


if __name__ == "__main__":
    main()


def findings():
    """Per-state list of overruns (L-MIN) and primary conflicts, with dates per year."""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import solve as SV
    R = json.load(open(os.path.join(ROOT, "out", "results.json")))
    out = []
    for st in sorted(R):
        S = SV.state_law_only(json.load(open(os.path.join(ROOT, "data", "states", st + ".json"))))
        ev = {e["id"]: e for e in S["events"]}
        lines = []
        for y in YEARS:
            a = R[st]["years"][y]["strict"]
            sol = a["sol"]
            over = sol["L-MIN"]["over"]
            # report only overruns not explained by an earlier overrun on their own path
            names = {o["event"] for o in over}
            for o in over:
                if any(p in names for p in o["path"][1:]):
                    continue
                lines.append("%s: %s (%s) can lawfully fall on %s = E+%s, after the %s (E+%d)%s; chain: %s" % (
                    y, o["event"], ev[o["event"]].get("citation", ""), o["date"], o["day"],
                    "certificate deadline" if o["threshold"] == a["T1"] else "relief deadline",
                    o["threshold"], "" if o["path_verified"] else " [rests on unverified text]",
                    " <- ".join(o["path"])))
            cal = SV.Cal(S, int(y), roll=False)
            for c, _w in SV.primary_conflicts(S, cal, "MIN"):
                lines.append("%s: CONFLICT %s (%s) deadline E+%s precedes %s (%s) at E+%s%s" % (
                    y, c["event"], ev[c["event"]].get("citation", ""), c["deadline_day"], c["pred"],
                    ev.get(c["pred"], {}).get("citation", "E"), c["pred_day"],
                    " + %d-day minimum delay" % c["min_delay"] if c.get("min_delay") else ""))
        if lines:
            out.append("## %s (%s)\n" % (st, R[st]["coverage"]) + "\n".join("- " + l for l in lines) + "\n")
    open(os.path.join(ROOT, "out", "findings.md"), "w").write("\n".join(out))


if __name__ == "__main__":
    main()
    findings()
