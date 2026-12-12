"""Parse the §2D1.1(c) Drug Quantity Table and the Note 8(D) Drug Conversion Tables
(2026 Guidelines Manual) and audit them with exact rational arithmetic.

Usage: python3 -I dqt.py <CHAPTER_2_D.txt>
"""
import re
import sys
import json
from fractions import Fraction as F

UNIT = {"KG": F(1000), "G": F(1), "MG": F(1, 1000), "units": F(1), "unit": F(1)}


def num(s):
    return F(s.replace(",", ""))


def norm_sub(s):
    s = s.strip().rstrip(";.").strip()
    s = re.sub(r"\s+", " ", s)
    s = s.replace("“", '"').replace("”", '"')
    s = re.sub(r"^(a|an) ", "", s)
    s = s.replace("Fentanyl (N-phenyl-N-[1-(2-phenylethyl)-4-piperidinyl] Propanamide)", "Fentanyl")
    return s


def parse_dqt(txt):
    a = txt.index("(c) DRUG QUANTITY TABLE")
    b = txt.index("*Notes to Drug Quantity Table")
    block = txt[a:b]
    lines = []
    for ln in block.splitlines():
        if "Guidelines Manual (November" in ln or ln.strip() in ("§2D1.1", ""):
            continue
        if ln.strip().startswith("CONTROLLED SUBSTANCES"):
            continue
        lines.append(ln)
    text = " ".join(l.strip() for l in lines)
    # split into level groups
    parts = re.split(r"\((\d+)\)\s+⚫", text)
    table = {}
    for i in range(1, len(parts), 2):
        grp = int(parts[i])
        body = "⚫" + parts[i + 1]
        m = re.search(r"Level (\d+)", body)
        level = int(m.group(1))
        body = body.replace(m.group(0), " ")
        entries = []
        for bullet in body.split("⚫")[1:]:
            for clause in re.split(r",\s+or\s+", bullet):
                clause = re.sub(r"\s+", " ", clause).strip()
                e = parse_clause(clause)
                if e is None:
                    raise ValueError("cannot parse: %r" % clause)
                entries.append(e)
        table[level] = entries
    return table


def parse_clause(c):
    U = r"(KG|G|MG|units)"
    m = re.match(r"^[Aa]t least ([\d,\.]+) ?" + U + r"? but less than ([\d,\.]+) " + U + r" of (.*)$", c)
    if m:
        lo, ulo, hi, uhi, s = m.groups()
        ulo = ulo or uhi
        return (norm_sub(s), num(lo) * UNIT[ulo], num(hi) * UNIT[uhi], uhi == "units")
    m = re.match(r"^([\d,\.]+) " + U + r" or more of (.*)$", c)
    if m:
        lo, u, s = m.groups()
        return (norm_sub(s), num(lo) * UNIT[u], None, u == "units")
    m = re.match(r"^[Ll]ess than ([\d,\.]+) " + U + r" of (.*)$", c)
    if m:
        hi, u, s = m.groups()
        return (norm_sub(s), F(0), num(hi) * UNIT[u], u == "units")
    return None


# Note 8(D) conversion factors, grams (or units/ml) -> grams of converted drug weight,
# transcribed for the substances that appear in the Drug Quantity Table.
CDW = {
    "Heroin": F(1000),
    "Cocaine": F(200),
    "Cocaine Base": F(3571),
    "PCP": F(1000),
    "PCP (actual)": F(10000),
    "Methamphetamine": F(2000),
    "Methamphetamine (actual)": F(20000),
    '"Ice"': F(20000),
    "Amphetamine": F(2000),
    "Amphetamine (actual)": F(20000),
    "LSD": F(100000),
    "Fentanyl": F(2500),
    "Fentanyl Analogue": F(10000),
    "Fentanyl-Related Substance": F(10000),
    "Marihuana": F(1),
    "Hashish": F(5),
    "Hashish Oil": F(50),
    "Ketamine": F(1),
    "Schedule I or II Depressants": F(1),
    "Schedule III substances (except Ketamine)": F(1),
    "Schedule IV substances (except Flunitrazepam)": F(1, 16),
    "Schedule V substances": F(1, 160),
    "Flunitrazepam": F(16),
    "Converted Drug Weight": F(1),
}


def audit(table):
    levels = sorted(table, reverse=True)
    subs = {}
    for L in levels:
        for (s, lo, hi, units) in table[L]:
            subs.setdefault(s, []).append((L, lo, hi))
    out = {"substances": sorted(subs), "gaps_overlaps": [], "cdw_mismatch": []}
    # 1. contiguity: for each substance, the intervals over levels must tile [0, inf)
    for s, rows in subs.items():
        rows = sorted(rows, key=lambda r: r[1])
        for (L1, lo1, hi1), (L2, lo2, hi2) in zip(rows, rows[1:]):
            if hi1 != lo2:
                out["gaps_overlaps"].append((s, L1, str(hi1), L2, str(lo2)))
        if rows[0][1] != 0:
            # lowest listed amount: below it the substance is not in the table at all
            out["gaps_overlaps"].append((s, "lowest-level-starts-at", str(rows[0][1])))
        if rows[-1][2] is not None:
            # top bracket is capped (e.g. Schedule III-V): fine, recorded
            out["gaps_overlaps"].append((s, "top-bracket-bounded", rows[-1][0], str(rows[-1][2])))
    # 2. CDW consistency: substance threshold * factor vs CDW threshold at the same level
    cdw_rows = {L: (lo, hi) for (L, lo, hi) in subs["Converted Drug Weight"]}
    for s, rows in subs.items():
        if s not in CDW:
            out["cdw_mismatch"].append((s, "no factor"))
            continue
        f = CDW[s]
        for (L, lo, hi) in rows:
            clo, chi = cdw_rows[L]
            if lo != 0 and lo * f != clo:
                out["cdw_mismatch"].append((s, L, "lower", str(lo), str(lo * f), str(clo)))
            if hi is not None and chi is not None and hi * f != chi:
                out["cdw_mismatch"].append((s, L, "upper", str(hi), str(hi * f), str(chi)))
    return out, subs


def level_of(subs, s, q):
    """Offense level for quantity q (grams or units) of a single substance s."""
    for (L, lo, hi) in subs[s]:
        if q >= lo and (hi is None or q < hi):
            return L
    return None


if __name__ == "__main__":
    txt = open(sys.argv[1], encoding="utf-8").read()
    table = parse_dqt(txt)
    n = sum(len(v) for v in table.values())
    print("levels:", sorted(table), "entries:", n)
    res, subs = audit(table)
    print("substances (%d):" % len(res["substances"]))
    for s in res["substances"]:
        print("   ", s, len(subs[s]))
    print("gaps/overlaps/bounds:")
    for g in res["gaps_overlaps"]:
        print("   ", g)
    print("CDW mismatches:")
    for g in res["cdw_mismatch"]:
        print("   ", g)
    json.dump({"table": {L: [(s, str(lo), None if hi is None else str(hi), u) for (s, lo, hi, u) in v]
                         for L, v in table.items()},
               "audit": res}, open(sys.argv[2], "w"), indent=1, default=str)
