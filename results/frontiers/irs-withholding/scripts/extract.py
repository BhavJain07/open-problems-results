#!/usr/bin/env python3
"""Extract every numeric table from an IRS Publication 15-T PDF with pdfplumber.

Usage:  extract.py <p15t.pdf> <year> <out.json>

All money values are stored as integer cents; percentages as integer percent.
Table kinds produced:
  annual  : Section 1 annual percentage-method schedules (STANDARD + checkbox)
  wb20    : Section 2 wage-bracket tables (Forms W-4 2020+), per pay period
  wb19    : Section 3 wage-bracket tables (Forms W-4 2019-), per period & status
  pm20    : Section 4 per-period percentage tables (W-4 2020+)
  pm19    : Section 5 per-period percentage tables (W-4 2019-)
  nra     : nonresident-alien add-on Tables 1 and 2
  allow   : Table 7 allowance values (section 5 worksheet)
"""
import json
import re
import sys

import pdfplumber

MONEY = re.compile(r"^\$?(\d{1,3}(?:,\d{3})*|\d+)(?:\.(\d\d))?$")
PCT = re.compile(r"^(\d+)%$")
PERIODS = ["WEEKLY", "BIWEEKLY", "SEMIMONTHLY", "MONTHLY", "QUARTERLY",
           "SEMIANNUAL", "ANNUAL", "DAILY"]
STATUS_HDR = [("Married Filing Jointly", "MFJ"),
              ("Single or Married Filing Separately", "S"),
              ("Head of Household", "HOH")]


def cents(tok):
    m = MONEY.match(tok)
    if not m:
        return None
    whole = int(m.group(1).replace(",", ""))
    frac = int(m.group(2)) if m.group(2) else 0
    return whole * 100 + frac


def lines_of(page, ytol=2.0):
    """Group words into text lines by vertical position; returns list of
    (top, [(x0, text), ...]) sorted top-to-bottom, words left-to-right."""
    words = page.extract_words(use_text_flow=False, keep_blank_chars=False,
                               x_tolerance=1.5, y_tolerance=2)
    words.sort(key=lambda w: (round(w["top"]), w["x0"]))
    out = []
    for w in words:
        if out and abs(out[-1][0] - w["top"]) <= ytol:
            out[-1][1].append((w["x0"], w["text"]))
        else:
            out.append([w["top"], [(w["x0"], w["text"])]])
    for ln in out:
        ln[1].sort()
    return [(t, ws) for t, ws in out]


def numeric_line(ws):
    """Return list of (x0, kind, value) if every token is $money or pct."""
    res = []
    for x, t in ws:
        t = t.replace("—", "").strip()
        if not t:
            continue
        p = PCT.match(t)
        if p:
            res.append((x, "pct", int(p.group(1))))
            continue
        if t.startswith("$"):
            c = cents(t)
            if c is None:
                return None
            res.append((x, "money", c))
            continue
        return None
    return res if res else None


def text_of(ws):
    return " ".join(t for _, t in ws)


def parse_pm_half(toks):
    """toks: numeric tokens of one schedule row (A,[B],C,D%,E)."""
    kinds = [k for _, k, _ in toks]
    vals = [v for _, _, v in toks]
    if kinds == ["money", "money", "money", "pct", "money"]:
        a, b, c, d, e = vals
    elif kinds == ["money", "money", "pct", "money"]:
        a, c, d, e = vals
        b = None
    else:
        raise ValueError(f"bad schedule row {toks}")
    return {"A": a, "B": b, "C": c, "D": d, "E": e}


def split_halves(toks, midx):
    """Split a two-schedule row after the first schedule's E column (the
    token following the first percentage)."""
    i = [k for _, k, _ in toks].index("pct")
    return toks[:i + 2], toks[i + 2:]


def main():
    pdf_path, year, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    res = {"year": int(year), "annual": {}, "wb20": {}, "wb19": {},
           "pm20": {}, "pm19": {}, "nra": {}, "allow": {}, "pages": {}}
    with pdfplumber.open(pdf_path) as pdf:
        for pno, page in enumerate(pdf.pages, start=1):
            lines = lines_of(page)
            full = "\n".join(text_of(ws) for _, ws in lines)
            midx = page.width / 2
            title = None
            for _, ws in lines[:6]:
                s = text_of(ws)
                if re.match(rf"^{year} (Wage Bracket|Percentage) Method Tables", s):
                    title = s
                    break
            if title is None:
                # NRA tables and Table 7 live on text pages
                parse_text_tables(page, lines, res)
                continue
            low = title.lower()
            if "automated payroll" in low:
                kind = "annual"
            elif "wage bracket" in low and "2020 or later" in low:
                kind = "wb20"
            elif "wage bracket" in low and "2019 or earlier" in low:
                kind = "wb19"
            elif "percentage" in low and "2020 or later" in low:
                kind = "pm20"
            elif "percentage" in low and "2019 or earlier" in low:
                kind = "pm19"
            else:
                continue
            res["pages"].setdefault(kind, []).append(pno)
            period = None
            status = None
            for top, ws in lines:
                s = text_of(ws)
                for p in PERIODS:
                    if re.search(rf"\b{p} Pay(roll)? Period", s):
                        period = p
                if kind in ("annual", "pm20"):
                    for name, code in STATUS_HDR:
                        if s.startswith(name) and numeric_line(ws) is None:
                            status = code
                if kind == "wb19":
                    if "MARRIED Persons" in s:
                        status = "M"
                    elif "SINGLE Persons" in s:
                        status = "S"
                toks = numeric_line(ws)
                if toks is None:
                    continue
                if kind in ("annual", "pm20", "pm19"):
                    if len(toks) not in (8, 10):
                        continue
                    left, right = split_halves(toks, midx)
                    L, R = parse_pm_half(left), parse_pm_half(right)
                    if kind == "annual":
                        tgt = res["annual"].setdefault(status, {"std": [], "cb": []})
                        tgt["std"].append(L)
                        tgt["cb"].append(R)
                    elif kind == "pm20":
                        tgt = res["pm20"].setdefault(period, {}).setdefault(
                            status, {"std": [], "cb": []})
                        tgt["std"].append(L)
                        tgt["cb"].append(R)
                    else:
                        tgt = res["pm19"].setdefault(period, {"M": [], "S": []})
                        tgt["M"].append(L)
                        tgt["S"].append(R)
                elif kind == "wb20":
                    if len(toks) != 8 or any(k != "money" for _, k, _ in toks):
                        raise ValueError(f"p{pno} bad wb20 row {s}")
                    v = [x for _, _, x in toks]
                    res["wb20"].setdefault(period, []).append(
                        {"lo": v[0], "hi": v[1],
                         "MFJ_std": v[2], "MFJ_cb": v[3],
                         "HOH_std": v[4], "HOH_cb": v[5],
                         "S_std": v[6], "S_cb": v[7], "page": pno})
                elif kind == "wb19":
                    if len(toks) != 13 or any(k != "money" for _, k, _ in toks):
                        raise ValueError(f"p{pno} bad wb19 row {s}")
                    v = [x for _, _, x in toks]
                    res["wb19"].setdefault(period, {}).setdefault(status, []).append(
                        {"lo": v[0], "hi": v[1], "w": v[2:], "page": pno})
    json.dump(res, open(out_path, "w"), indent=1)


def parse_text_tables(page, lines, res):
    """NRA Table 1/2 and Table 7 (allowance values)."""
    for i, (top, ws) in enumerate(lines):
        s = text_of(ws)
        # Table 7 header row of section-5 worksheet: 'Table 7 Annually Semiannually ...'
        if re.match(r"^Table [67]\b", s) and "Annually" in s and "Semiannually" in s:
            nxt = numeric_line(lines[i + 1][1]) if i + 1 < len(lines) else None
            if nxt:
                names = ["ANNUAL", "SEMIANNUAL", "QUARTERLY", "MONTHLY",
                         "SEMIMONTHLY", "BIWEEKLY", "WEEKLY", "DAILY"]
                res["allow"] = dict(zip(names, [v for _, _, v in nxt]))
    # NRA: rows like 'Weekly . . . $22.10' possibly sharing a line with other text.
    W, H = page.width, page.height
    cols = [lines_of(page.crop((0, 0, W / 2, H))),
            lines_of(page.crop((W / 2, 0, W, H)))]
    cur = None
    for top, ws in cols[0] + cols[1]:
        s = text_of(ws)
        if s.startswith("Table 1") and len(s) < 12:
            cur = "T1"
        elif s.startswith("Table 2") and len(s) < 12:
            cur = "T2"
        if cur is None:
            continue
        m = re.match(r"^(Weekly|Biweekly|Semimonthly|Monthly|Quarterly|Semiannually|Annually|period\))[ .]*\$?([\d,]+\.\d\d)", s)
        if m:
            key = {"period)": "Daily"}.get(m.group(1), m.group(1))
            res["nra"].setdefault(cur, {})[key] = cents(m.group(2))
            if key == "Daily":
                cur = None


if __name__ == "__main__":
    main()
