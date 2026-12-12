#!/usr/bin/env python3
"""Cross-validate the pdfplumber extraction against an independent text engine
(poppler pdftotext -layout), page by page, and run structural sanity checks.

Usage: crossval.py <pdftotext.txt> <tYEAR.json>
Every numeric cell extracted by pdfplumber must appear, in the same order, among
the purely-numeric lines that poppler finds on the same page.
"""
import json
import re
import sys

TOK = re.compile(r"^\$[\d,]+(?:\.\d\d)?$|^\d+%$")


def tok_val(t):
    if t.endswith("%"):
        return ("pct", int(t[:-1]))
    t = t[1:].replace(",", "")
    if "." in t:
        a, b = t.split(".")
        return ("money", int(a) * 100 + int(b))
    return ("money", int(t) * 100)


def poppler_pages(txt):
    pages = open(txt).read().split("\f")
    out = []
    for p in pages:
        rows = []
        for ln in p.splitlines():
            toks = ln.split()
            if toks and all(TOK.match(t) for t in toks) and toks[0].startswith("$"):
                rows.append([tok_val(t) for t in toks])
        out.append(rows)
    return out


def plumber_rows(d):
    """Rebuild per-page row sequences from the JSON (wb tables carry page)."""
    pages = {}
    for per, rows in d["wb20"].items():
        for r in rows:
            pages.setdefault(r["page"], []).append(
                [("money", r[k]) for k in ("lo", "hi", "MFJ_std", "MFJ_cb",
                                           "HOH_std", "HOH_cb", "S_std", "S_cb")])
    for per, sts in d["wb19"].items():
        for st, rows in sts.items():
            for r in rows:
                pages.setdefault(r["page"], []).append(
                    [("money", r["lo"]), ("money", r["hi"])] + [("money", x) for x in r["w"]])
    return pages


def sched_tokens(row):
    t = [("money", row["A"])]
    if row["B"] is not None:
        t.append(("money", row["B"]))
    t += [("money", row["C"]), ("pct", row["D"]), ("money", row["E"])]
    return t


def main():
    txt, js = sys.argv[1], sys.argv[2]
    d = json.load(open(js))
    pp = poppler_pages(txt)
    problems = []
    ncells = 0
    # 1. wage-bracket pages: exact row-by-row equality
    for pno, rows in plumber_rows(d).items():
        prow = pp[pno - 1]
        if prow != rows:
            problems.append(f"page {pno}: wb rows differ (plumber {len(rows)} vs poppler {len(prow)})")
        ncells += sum(len(r) for r in rows)
    # 2. schedule tables: multiset of all schedule-row tokens on those pages
    sched_pages = d["pages"].get("annual", []) + d["pages"].get("pm20", []) + d["pages"].get("pm19", [])
    pop_seq = []
    for pno in sched_pages:
        for r in pp[pno - 1]:
            pop_seq += r
    pl_seq = []
    for st in d["annual"].values():
        for k in ("std", "cb"):
            for r in st[k]:
                pl_seq += sched_tokens(r)
    for per in d["pm20"].values():
        for st in per.values():
            for k in ("std", "cb"):
                for r in st[k]:
                    pl_seq += sched_tokens(r)
    for per in d["pm19"].values():
        for k in ("M", "S"):
            for r in per[k]:
                pl_seq += sched_tokens(r)
    ncells += len(pl_seq)
    if sorted(pop_seq) != sorted(pl_seq):
        problems.append(f"schedule tokens differ: plumber {len(pl_seq)} poppler {len(pop_seq)}")
    # 3. structural checks on wage-bracket tables
    def chk_rows(name, rows, cols):
        if rows[0]["lo"] != 0:
            problems.append(f"{name}: first row does not start at $0")
        for i in range(len(rows)):
            r = rows[i]
            if r["hi"] <= r["lo"]:
                problems.append(f"{name}: empty/negative row {r['lo']}-{r['hi']}")
            if i + 1 < len(rows) and rows[i + 1]["lo"] != r["hi"]:
                problems.append(f"{name}: GAP/OVERLAP between row ending {r['hi']} and row starting {rows[i+1]['lo']}")
    for per, rows in d["wb20"].items():
        chk_rows(f"wb20 {per}", rows, None)
    for per, sts in d["wb19"].items():
        for st, rows in sts.items():
            chk_rows(f"wb19 {per} {st}", rows, None)
    print(f"{d['year']}: {ncells} numeric cells cross-checked; "
          f"{len(problems)} problem(s)")
    for p in problems:
        print("  ", p)


if __name__ == "__main__":
    main()
