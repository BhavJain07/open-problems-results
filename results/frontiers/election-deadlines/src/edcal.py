"""Exact calendar arithmetic for presidential-election deadlines.

All dates are datetime.date. Federal anchors follow 3 U.S.C. 1, 5 and 7 (as amended by ECRA 2022).
"""
import datetime as dt
import re

ONE = dt.timedelta(days=1)
WD = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
MON = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
ORD = {"first": 1, "1st": 1, "second": 2, "2nd": 2, "third": 3, "3rd": 3, "fourth": 4, "4th": 4,
       "fifth": 5, "5th": 5, "last": -1}


def nth_weekday(year, month, weekday, n):
    """n-th (1-based; -1 = last) given weekday of month."""
    if n > 0:
        d = dt.date(year, month, 1)
        d += dt.timedelta((weekday - d.weekday()) % 7)
        return d + dt.timedelta(7 * (n - 1))
    nxt = dt.date(year + (month == 12), month % 12 + 1, 1)
    d = nxt - ONE
    return d - dt.timedelta((d.weekday() - weekday) % 7)


def election_day(year):
    """3 U.S.C. 1 / 2 U.S.C. 7: Tuesday next after the first Monday in November."""
    return nth_weekday(year, 11, 0, 1) + ONE


def electors_meet(year):
    """3 U.S.C. 7: first Tuesday after the second Wednesday in December."""
    w2 = nth_weekday(year, 12, 2, 2)
    return w2 + dt.timedelta(6)  # Tuesday is always 6 days after a Wednesday


def federal(year):
    E = election_day(year)
    M = electors_meet(year)
    return {
        "E": E,
        "meet": M,
        "cert_deadline": M - dt.timedelta(6),        # 3 U.S.C. 5(a)(1)
        "relief_deadline": M - ONE,                  # 3 U.S.C. 5(c)(1)(B): relief granted prior to meeting
        "joint_session": dt.date(year + 1, 1, 6),    # 3 U.S.C. 15
    }


# ---------------------------------------------------------------- holidays
def _norm(rule):
    r = re.sub(r"\(.*?\)", " ", rule).strip().lower().replace(",", " ")
    r = re.sub(r"\s+", " ", r).strip()
    r = re.sub(r" (at )?(noon|\d+(:\d+)? ?[ap]\.?m\.?)$", "", r)
    r = re.sub(r"^(noon|midnight) on (the )?", "", r)
    r = r.replace("general election day", "e").replace("election day", "e")
    r = r.replace("general election", "election").replace("the election", "e")
    return r.strip()


def rule_struct(rule):
    """Parse a day rule into a small term language (mirrored by the Lean `DayRule`):
       ('E',) | ('fixed', m, d) | ('afterE', wd, n) | ('nthwd', m, wd, n) | ('plus', r, k) |
       ('minus', r, k) | ('afterW2Dec', wd)   [first weekday wd after the 2nd Wednesday of December]"""
    r = _norm(rule)
    m = re.fullmatch(r"(\d+) days? before (.*)", r)
    if m:
        return ("minus", rule_struct(m.group(2)), int(m.group(1)))
    m = re.fullmatch(r"day before (.*)", r)
    if m:
        return ("minus", rule_struct(m.group(1)), 1)
    m = re.fullmatch(r"(day after|friday after) (.*)", r)
    if m and not (m.group(1) == "friday after" and m.group(2) in ("e",)):
        return ("plus", rule_struct(m.group(2)), 1)
    m = re.fullmatch(r"last day of (nov|dec)[a-z]*", r)
    if m:
        return ("fixed", 11, 30) if m.group(1) == "nov" else ("fixed", 12, 31)
    m = re.fullmatch(r"(first|1st) (mon|tue|wed|thu|fri)[a-z]* after (the )?(second|2nd) wednesday in december", r)
    if m:
        return ("afterW2Dec", WD[m.group(2)])
    m = re.fullmatch(r"(?:(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th) )?"
                     r"(mon|tue|wed|thu|fri|sat|sun)[a-z]* (?:next )?(?:after|following) e", r)
    if m:
        return ("afterE", WD[m.group(2)], ORD[m.group(1)] if m.group(1) else 1)
    if r in ("e", "election day", "general election day"):
        return ("E",)
    if "first tuesday after first monday" in r or re.fullmatch(r"(day of )?(the )?e( in november)?", r) \
            or "election in november" in r:
        return ("E",)
    if r in ("thanksgiving", "thanksgiving day"):
        return ("nthwd", 11, 3, 4)
    m = re.fullmatch(r"(\d{1,2})-(\d{1,2})", r)
    if m:
        return ("fixed", int(m.group(1)), int(m.group(2)))
    m = re.fullmatch(r"(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th|last) "
                     r"(mon|tue|wed|thu|fri|sat|sun)[a-z]* (?:in |of )?([a-z]{3})[a-z]*", r)
    if m:
        return ("nthwd", MON[m.group(3)], WD[m.group(2)], ORD[m.group(1)])
    m = re.fullmatch(r"([a-z]{3})[a-z]* (\d{1,2})", r)
    if m and m.group(1) in MON:
        return ("fixed", MON[m.group(1)], int(m.group(2)))
    raise ValueError("unparsed day rule: %r" % rule)


def eval_struct(t, year, E=None):
    E = E or election_day(year)
    k = t[0]
    if k == "E":
        return E
    if k == "fixed":
        return dt.date(year + (1 if t[1] < 6 else 0), t[1], t[2])
    if k == "afterE":
        d = E + ONE
        d += dt.timedelta((t[1] - d.weekday()) % 7)
        return d + dt.timedelta(7 * (t[2] - 1))
    if k == "nthwd":
        return nth_weekday(year + (1 if t[1] < 6 else 0), t[1], t[2], t[3])
    if k == "plus":
        return eval_struct(t[1], year, E) + dt.timedelta(t[2])
    if k == "minus":
        return eval_struct(t[1], year, E) - dt.timedelta(t[2])
    if k == "afterW2Dec":
        w2 = nth_weekday(year, 12, 2, 2)
        return w2 + dt.timedelta((t[1] - 2) % 7 or 7)
    raise ValueError(t)


def parse_day_rule(rule, year, E=None):
    return eval_struct(rule_struct(rule), year, E)


def observed(d, rule):
    rule = (rule or "").lower()
    if d.weekday() == 6 and "sunday" in rule:
        return d + ONE
    if d.weekday() == 5 and "saturday" in rule and "friday" in rule:
        return d - ONE
    if d.weekday() == 5 and "saturday" in rule and "monday" in rule:
        return d + 2 * ONE
    return d


DEFAULT_HOLIDAYS = [  # used only when a state file lists none (flagged as an assumption)
    {"name": "Veterans Day", "rule": "11-11", "observed": "if Sunday then Monday; if Saturday then Friday"},
    {"name": "Thanksgiving", "rule": "4th Thu Nov", "observed": "none"},
    {"name": "Christmas", "rule": "12-25", "observed": "if Sunday then Monday; if Saturday then Friday"},
    {"name": "New Year", "rule": "1-1", "observed": "if Sunday then Monday"},
]


def holiday_set(hols, year):
    out = {}
    E = election_day(year)
    for h in hols:
        rule = h.get("rule", "")
        if not rule or rule.lower().startswith(("n/a", "none")):
            continue
        try:
            d = parse_day_rule(rule, year, E)
        except ValueError:
            continue
        out[d] = h.get("name", rule)
        o = observed(d, h.get("observed", ""))
        if o != d:
            out[o] = h.get("name", rule) + " (observed)"
    return out


def is_business(d, hset):
    return d.weekday() < 5 and d not in hset


def add_business(d, n, hset):
    """n-th business day after d (d itself excluded). n=0 -> d."""
    k = 0
    while k < n:
        d += ONE
        if is_business(d, hset):
            k += 1
    return d


def sub_business(d, n, hset):
    k = 0
    while k < n:
        d -= ONE
        if is_business(d, hset):
            k += 1
    return d


def roll_forward(d, hset):
    while not is_business(d, hset):
        d += ONE
    return d
