"""Helpers for editing sweep state JSON files in place (the JSON files are now the source of truth)."""
import json, os
ROOT = "./lean-frontiers/election-deadlines"
PARTIAL = "PARTIAL SWEEP: built from secondary compilations only; official statute spot-check not yet done for this state."

def load(st):
    return json.load(open(os.path.join(ROOT, "data", "states", st + ".json")))

def save(st, d):
    with open(os.path.join(ROOT, "data", "states", st + ".json"), "w") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)

def off(n, sem="no_later_than_after", unit="calendar", anchor="E"):
    return {"type": "offset", "anchor": anchor, "n": n, "unit": unit, "semantics": sem}
def ab(rule): return {"type": "absolute", "rule": rule}
def fed(rule): return {"type": "federal", "rule": rule}
def nodl(sem): return {"type": "none", "semantics": sem}

def V(id, label, kind, after, deadline, cit, url, quote, notes="", cond="", pres=False, verified=True, **extra):
    e = {"id": id, "label": label, "kind": kind, "after": after, "deadline": deadline,
         "presidential_specific": pres, "conditional": cond, "citation": cit, "url": url,
         "quote": quote, "verified": verified, "notes": notes}
    e.update(extra)
    return e

def put(d, e, before=None):
    for i, x in enumerate(d["events"]):
        if x["id"] == e["id"]:
            d["events"][i] = e
            return
    if before:
        for i, x in enumerate(d["events"]):
            if x["id"] == before:
                d["events"].insert(i, e); return
    d["events"].append(e)

def drop(d, id):
    d["events"] = [x for x in d["events"] if x["id"] != id]

def get(d, id):
    return next(x for x in d["events"] if x["id"] == id)

def spotchecked(d, oq_keep=None, law="", extra_oq=None):
    """Replace the PARTIAL marker with a spot-check note."""
    oq = [q for q in d.get("open_questions", []) if q != PARTIAL and not q.startswith("PRIORITY spot-check") and not q.startswith("Spot-check")]
    if any(x["id"] == "recount_request" for x in d["events"]):
        oq = [q for q in oq if not q.startswith("Recount request window: not stated")]
    if oq_keep is not None:
        oq = oq_keep
    oq = ["SWEEP + SPOT-CHECK: events marked verified=true were read in official statute text saved under sources/sweep/; others remain from secondary compilations."] + oq + (extra_oq or [])
    d["open_questions"] = oq
    if law:
        d["law_current_through"] = law

def gov_federal(d, after, cit="", notes="No state statute dating the governor's certificate of ascertainment was found; federal deadline only."):
    put(d, V("governor_certificate", "Governor issues certificate of ascertainment", "admin", after,
             fed("6 days before electors meet"), cit or "3 U.S.C. § 5(a)(1)", "", "", notes=notes, verified=False, federal_only=True))
