"""Deterministic fact extraction from one unit of Annex I text (any of the 24 languages).

facts(text) -> dict with
  nums : list of (value: Fraction (absolute), negative: bool, unit_token: str, start, end)
  cas  : list of CAS registry numbers (normalised "nnnnn-nn-n")
  refs : list of control-code references, normalised to Latin labels ("3A001.a.7")
Python standard library only.
"""
import re
from fractions import Fraction

SPACES = "       "
HYPH = "‐‑‒"

GREEK_LBL = {}
_g = ["α", "β", "γ", "δ", "ε", "στ", "ζ", "η", "θ", "ι", "ια", "ιβ", "ιγ", "ιδ", "ιε", "ιστ", "ιζ",
      "ιη", "ιθ", "κ", "κα", "κβ", "κγ", "κδ", "κε", "κστ"]
for k, g in enumerate(_g):
    GREEK_LBL[g] = "abcdefghijklmnopqrstuvwxyz"[k]
CYR_LBL = {"а": "a", "б": "b", "в": "c", "г": "d", "д": "e", "е": "f", "ж": "g", "з": "h", "и": "i",
           "й": "j", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "q", "с": "r",
           "т": "s", "у": "t", "ф": "u", "х": "v", "ц": "w", "ч": "x", "ш": "y", "щ": "z"}

LET = r"(?:[a-z]{1,2}|[α-ω]{1,3}|[а-я]{1,2})"
DIG = r"(?:[0-9]{1,2})"
SEP = r"[.)]{0,2}\(?"
REF_RE = re.compile(r"(?<![0-9A-Za-z])([0-9][A-E][0-9]{3})((?:" + SEP + LET + r"(?![A-Za-zα-ωа-яÀ-ɏ])(?:" + SEP + DIG + r"(?![0-9])(?:" + SEP + LET + r"(?![A-Za-zα-ωа-яÀ-ɏ])(?:" + SEP + DIG + r"(?![0-9])(?:" + SEP + LET + r"(?![A-Za-zα-ωа-яÀ-ɏ]))?)?)?)?)?)[.)]?")
HOMO = str.maketrans({"Α": "A", "Β": "B", "Ε": "E", "А": "A", "В": "B", "С": "C", "Е": "E", "Δ": "D", "Γ": "C"})
CODE_RE = re.compile(r"(?<![0-9A-Za-z])([0-9])([A-EΑΒΕАВСЕΔΓ])([0-9]{3})")
CAS_RE = re.compile(r"(?<![0-9-–])([0-9]{2,7})\s?[-–]\s?([0-9]{2})\s?[-–]\s?([0-9])(?![0-9])")
BADCAS_RE = re.compile(r"CAS\s*:?\s*([0-9]{2,7}(?:[-–][0-9]{3}|[-–v]{1,2}[0-9]{2}[-–v]{1,2}[0-9]))(?![0-9])")
POW2_RE = re.compile(r"10\s*([-–]?)\s*\^\(\s*([-–]?)\s*([0-9]+)\s*([^()]*)\)")
POW_RE = re.compile(r"10\s*\^\(\s*([-–]?)\s*([0-9]+)\s*\)")
NUM_RE = re.compile(r"(?<![0-9A-Za-zÀ-ɏͰ-ϿЀ-ӿ_^])([0-9]{1,3}(?: [0-9]{3})+(?![0-9])|[0-9]+)(?:[.,]([0-9]+))?")
UNIT_RE = re.compile(r"\s?([^\s0-9,;()\[\]]+)")


def cas_ok(c):
    d = c.replace("-", "")
    body, chk = d[:-1], int(d[-1])
    return sum((i + 1) * int(x) for i, x in enumerate(reversed(body))) % 10 == chk


def norm(text):
    for c in SPACES:
        text = text.replace(c, " ")
    for c in HYPH:
        text = text.replace(c, "-")
    text = text.replace("−", "-")
    text = CODE_RE.sub(lambda m: m.group(1) + m.group(2).translate(HOMO) + m.group(3), text)
    return text


CYR_HOMO = {"а": "a", "е": "e", "с": "c", "о": "o", "р": "p", "х": "x"}


def lbl(x):
    if len(x) == 1 and x in CYR_HOMO:
        return CYR_HOMO[x]
    if x in GREEK_LBL:
        return GREEK_LBL[x]
    if all(c in CYR_LBL for c in x) and x:
        return "".join(CYR_LBL[c] for c in x)
    return x


def norm_ref(code, tail):
    parts = [p for p in re.split(r"[.()]+|(?<=[0-9])(?=[^0-9])|(?<=[^0-9])(?=[0-9])", tail) if p]
    return ".".join([code] + [lbl(p) for p in parts])


def facts(text):
    t = norm(text)
    refs = []

    def rref(m):
        refs.append(norm_ref(m.group(1), m.group(2)))
        return " § "

    t = REF_RE.sub(rref, t)
    cas = []

    def rcas(m):
        cas.append("%s-%s-%s" % (m.group(1), m.group(2), m.group(3)))
        return " § "

    t = CAS_RE.sub(rcas, t)
    badcas = BADCAS_RE.findall(t)
    # powers of ten -> placeholder token  ⟨E±n⟩ ; drop sub/superscript contents otherwise
    t = POW2_RE.sub(lambda m: " ⟨E%s%s⟩%s" % ("-" if (m.group(1) or m.group(2)) else "", m.group(3), (" " + m.group(4)) if m.group(4).strip() else ""), t)
    # "x 10-4" written without superscript (typographic defect, read as 10^-4)
    t = re.sub(r"([×x]\s*)10\s?[-–]\s?([0-9]{1,2})(?![0-9,.])", lambda m: m.group(1) + "⟨E-%s⟩" % m.group(2), t)
    sup_units = []
    t = re.sub(r"\^\(([^()]*)\)", lambda m: "^" + re.sub(r"[0-9]", lambda d: "¹²³⁴⁵⁶⁷⁸⁹⁰"["1234567890".index(d.group(0))], m.group(1)), t)
    t = re.sub(r"_\(([^()]*)\)", lambda m: re.sub(r"[0-9]", lambda d: "₁₂₃₄₅₆₇₈₉₀"["1234567890".index(d.group(0))], m.group(1)), t)
    nums = []
    spans = [(m.start(), m.end()) for m in re.finditer(r"⟨E-?[0-9]+⟩", t)]
    consumed = []
    for m in NUM_RE.finditer(t):
        if any(a <= m.start() < b for a, b in spans + consumed):
            continue
        ip = m.group(1).replace(" ", "")
        fp = m.group(2) or ""
        val = Fraction(int(ip + fp), 10 ** len(fp))
        end = m.end()
        # mantissa x 10^n
        mm = re.match(r"\s*[×x·*]\s*⟨E(-?)([0-9]+)⟩", t[end:])
        if mm:
            e = int(mm.group(2)) * (-1 if mm.group(1) else 1)
            val = val * (Fraction(10) ** e)
            end = end + mm.end()
            consumed.append((m.end(), end))
        neg = False
        s = m.start()
        if s > 0 and t[s - 1] in "-–":
            before = t[:s - 1].rstrip()
            if s - 1 == 0 or t[s - 2] in " (/[≥≤<>=±" or (s - 2 >= 0 and t[s - 2] == " " and (not before or not before[-1].isdigit())):
                neg = True
        um = UNIT_RE.match(t[end:])
        unit = um.group(1) if um else ""
        unit = unit.split(":")[0].rstrip(".")
        nums.append((val, neg, unit, s, end))
    for m in re.finditer(r"⟨E(-?)([0-9]+)⟩", t):
        # stand-alone powers of ten not consumed by a mantissa
        st = m.start()
        if any(a <= st < b for a, b in consumed):
            continue
        e = int(m.group(2)) * (-1 if m.group(1) else 1)
        um = UNIT_RE.match(t[m.end():])
        nums.append((Fraction(10) ** e, False, um.group(1) if um else "", st, m.end()))
    nums.sort(key=lambda x: x[3])
    return {"nums": nums, "cas": cas, "refs": refs, "t": t, "badcas": badcas}


if __name__ == "__main__":
    import sys
    for s in sys.argv[1:]:
        f = facts(s)
        print([(str(v), n, u) for v, n, u, a, b in f["nums"]], f["cas"], f["refs"])
