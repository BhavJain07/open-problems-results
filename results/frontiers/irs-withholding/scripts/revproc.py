#!/usr/bin/env python3
"""Parse the IRC section 1(j) rate tables (Tables 1-3) and the standard
deduction from the annual inflation-adjustment Revenue Procedures.

Usage: revproc.py <revproc_dir> <out.json>
Output, per tax year: {"MFJ"|"HOH"|"S": {"thr": [...], "base": [...],
"rate": [...]}, "SD": {...}} with money in integer cents.
thr[i] is the lower end of bracket i (thr[0] = 0).
"""
import json
import re
import sys

FILES = {2020: "rp-19-44", 2021: "rp-20-45", 2022: "rp-21-45", 2023: "rp-22-38",
         2024: "rp-23-34", 2025: "rp-24-40", 2026: "rp-25-32", 2027: "rp-26-35"}


def c(s):
    s = s.replace(",", "")
    if "." in s:
        a, b = s.split(".")
        return int(a) * 100 + int(b.ljust(2, "0")[:2])
    return int(s) * 100


def parse_table(txt, header_re):
    m = re.search(header_re, txt)
    if not m:
        raise ValueError(header_re)
    seg = txt[m.end():m.end() + 2500]
    # first row
    first = re.search(r"Not over \$([\d,]+)\s+(\d+)% of the taxable income", seg)
    rows = [(0, 0, int(first.group(2)))]
    for mm in re.finditer(r"Over \$([\d,]+)(?: but)?(?: not over)?\s+\$([\d,]+(?:\.\d+)?) plus (\d+)% of", seg):
        rows.append((c(mm.group(1)), c(mm.group(2)), int(mm.group(3))))
        if len(rows) == 7:
            break
    if len(rows) != 7:
        raise ValueError(f"{header_re}: found {len(rows)} rows")
    return {"thr": [r[0] for r in rows], "base": [r[1] for r in rows],
            "rate": [r[2] for r in rows]}


def parse_sd(txt):
    i = [m.start() for m in re.finditer(r"Standard Deduction", txt)]
    out = {}
    for start in i:
        seg = txt[start:start + 1500]
        a = re.search(r"Married Individuals Filing Joint Returns[^\n$]*\$([\d,]+)", seg)
        h = re.search(r"Heads of Households \(§ 1\(j\)\(2\)\(B\)\)\s+\$([\d,]+)", seg)
        s = re.search(r"Unmarried Individuals \(other than Surviving Spouses[^\n$]*\$([\d,]+)", seg)
        if a and h and s:
            out = {"MFJ": c(a.group(1)), "HOH": c(h.group(1)), "S": c(s.group(1))}
            break
    if not out:
        raise ValueError("standard deduction not found")
    return out


def main():
    d, outp = sys.argv[1], sys.argv[2]
    res = {}
    for y, f in FILES.items():
        txt = open(f"{d}/{f}.txt").read()
        res[y] = {
            "source": f"Rev. Proc. {f[3:5]}-{f[6:]}",
            "MFJ": parse_table(txt, r"TABLE 1\s*[-–]\s*Section 1\(j\)\(2\)\(A\)"),
            "HOH": parse_table(txt, r"TABLE 2\s*[-–]\s*Section 1\(j\)\(2\)\(B\)"),
            "S": parse_table(txt, r"TABLE 3\s*[-–]\s*Section 1\(j\)\(2\)\(C\)"),
            "SD": parse_sd(txt),
        }
    json.dump(res, open(outp, "w"), indent=1)
    for y, r in res.items():
        print(y, r["source"], "SD", r["SD"], "MFJ thr", [t // 100 for t in r["MFJ"]["thr"]])


if __name__ == "__main__":
    main()
