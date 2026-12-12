"""Check that every quoted statutory passage marked verified=true occurs in the saved source texts.

A quote is split at ellipses ("...", "…") and at "[...]" editorial insertions; each fragment of at
least 4 words must occur (after normalising case, whitespace, quotes and dashes) in some file under
sources/<STATE>/ (or sources/sweep/ for sweep states).
Usage: python -I src/check_quotes.py [STATE ...]  -> prints per-state counts and failing fragments.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def norm(s):
    s = s.lower()
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("—", "-").replace("–", "-").replace("§", "s").replace(" ", " ")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def corpus(st, coverage):
    dirs = [os.path.join(ROOT, "sources", st)]
    if coverage == "sweep":
        dirs.append(os.path.join(ROOT, "sources", "sweep"))
    txt = []
    for d in dirs:
        for f in glob.glob(os.path.join(d, "**", "*"), recursive=True):
            if os.path.isfile(f) and not f.endswith((".pdf", ".html", ".htm")):
                try:
                    txt.append(norm(open(f, errors="ignore").read()))
                except OSError:
                    pass
            elif f.endswith((".html", ".htm")):
                raw = open(f, errors="ignore").read()
                raw = re.sub(r"<[^>]+>", " ", raw)
                txt.append(norm(raw))
    return "\n".join(txt)


def fragments(q):
    q = re.sub(r"\[[^\]]*\]", "...", q)
    parts = re.split(r"\.\.\.|…", q)
    return [p for p in (norm(x) for x in parts) if len(p.split()) >= 4]


def main(argv):
    total_bad = 0
    report = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "states", "*.json"))):
        st = os.path.basename(f)[:-5]
        if argv[1:] and st not in argv[1:]:
            continue
        S = json.load(open(f))
        text = corpus(st, S.get("coverage"))
        n_ver = n_ok = 0
        bad = []
        items = [(e["id"], e) for e in S["events"]]
        items += [("time_computation", S.get("time_computation") or {})]
        for k, c in enumerate(S.get("conflicts") or []):
            for q in c.get("quotes", []):
                items.append(("conflict%d" % k, {"quote": q, "verified": True}))
        for i, e in items:
            if not e.get("verified", False) or not e.get("quote"):
                continue
            n_ver += 1
            frs = fragments(e["quote"])
            miss = [fr for fr in frs if fr not in text]
            if miss:
                bad.append((i, miss[0][:90]))
            else:
                n_ok += 1
        report[st] = {"verified_quotes": n_ver, "found": n_ok, "missing": bad}
        total_bad += len(bad)
        print("%s: %d verified quotes, %d found in sources, %d not found" % (st, n_ver, n_ok, len(bad)))
        for b in bad:
            print("    MISSING", b)
    json.dump(report, open(os.path.join(ROOT, "out", "quote_check.json"), "w"), indent=1)
    print("TOTAL missing:", total_bad)


if __name__ == "__main__":
    main(sys.argv)
