"""Parse NIST-JANAF text tables into exact rational data with rounding intervals.

Every printed decimal d with k digits after the point is read as the exact
rational interval [d - 5*10^-(k+1), d + 5*10^-(k+1)] (half a unit in the last
printed place).  Nothing is ever converted to floating point.
"""
from fractions import Fraction as F
import os, re, glob

COLS = ["Cp", "S", "gef", "dH", "fH", "fG", "logK"]


def is_num(tok):
    return re.fullmatch(r"[-+]?(\d+\.?\d*|\.\d+)", tok) is not None


def val(tok):
    """exact value and half-ulp of a printed decimal token"""
    tok = tok.strip()
    neg = tok.startswith("-")
    t = tok.lstrip("+-")
    if "." in t:
        ip, fp = t.split(".")
    else:
        ip, fp = t, ""
    k = len(fp)
    v = F(int(ip or "0") * 10 ** k + int(fp or "0"), 10 ** k)
    if neg:
        v = -v
    return v, F(1, 2 * 10 ** k)


class Row:
    def __init__(self, T, vals, note, line, lineno):
        self.T = T          # exact Fraction
        self.v = vals       # dict col -> (value, halfulp, token)
        self.note = note    # trailing text (transition labels) or None
        self.line = line
        self.lineno = lineno


class Table:
    def __init__(self, path):
        self.id = os.path.basename(path)[:-4]
        self.path = path
        with open(path, encoding="latin-1") as fh:
            lines = fh.read().splitlines()
        head = lines[0].split("\t")
        self.name = head[0].strip()
        self.formula = head[1].strip() if len(head) > 1 else ""
        self.rows = []
        for i, ln in enumerate(lines[2:], start=3):
            if not ln.strip():
                continue
            toks = ln.split()
            if not is_num(toks[0]):
                continue
            T = val(toks[0])[0]
            vals = {}
            note = None
            j = 1
            for c in COLS:
                if j >= len(toks):
                    break
                tk = toks[j]
                if tk == "INFINITE":
                    j += 1
                    continue
                if not is_num(tk):
                    note = " ".join(toks[j:])
                    break
                vals[c] = val(tk) + (tk,)
                j += 1
            if j < len(toks) and note is None:
                note = " ".join(toks[j:])
            self.rows.append(Row(T, vals, note, ln, i))

    # formula parsing ------------------------------------------------------
    def composition(self):
        m = re.fullmatch(r"(.*?)([+-]?)\((.*)\)", self.formula)
        if not m:
            return None
        body, ch, phase = m.groups()
        comp = {}
        for el, n in re.findall(r"([A-Z][a-z]?)(\d+)", body):
            comp[el] = comp.get(el, 0) + int(n)
        if "".join(f"{e}{n}" for e, n in re.findall(r"([A-Z][a-z]?)(\d+)", body)) != body:
            return None
        charge = {"": 0, "+": 1, "-": -1}[ch]
        return comp, charge, phase


def load_all(d):
    out = {}
    for p in sorted(glob.glob(os.path.join(d, "*.txt"))):
        try:
            t = Table(p)
        except Exception as e:  # noqa
            print("PARSE FAIL", p, e)
            continue
        out[t.id] = t
    return out


def load_electron(path):
    """The electron-gas table is only published as HTML; extract its numeric rows."""
    html = open(path, encoding="latin-1").read()
    rows = []
    for tr in re.findall(r"<TR>(.*?)</TR>", html, re.S | re.I):
        cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<TD[^>]*>(.*?)</TD>", tr, re.S | re.I)]
        cells = [c for c in cells if c]
        if cells and is_num(cells[0]):
            rows.append(cells)
    return rows
