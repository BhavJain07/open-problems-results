"""Arithmetic check of paired temperatures "T K (t °C)" in every language: t must equal T - 273,15.
Usage: python3 -I check_temps.py SRCDIR 'work/TAG_%s.jsonl'"""
import sys, json, re
from fractions import Fraction
sys.path.insert(0, sys.argv[1])
from facts import norm
LANGS = "EN BG ES CS DA DE ET EL FR GA HR IT LV LT HU MT NL PL PT RO SK SL FI SV".split()
NUM = r"([0-9]{1,3}(?: [0-9]{3})*(?:[.,][0-9]+)?|[0-9]+(?:[.,][0-9]+)?)"
PAT = re.compile(NUM + r"\s?K\s?\(\s?([-–]?)\s?" + NUM + r"\s?°\s?C")
PAT2 = re.compile(NUM + r"\s?°\s?C\s?\(\s?" + NUM + r"\s?K\s?\)")
def val(s):
    s = s.replace(" ", "").replace(",", ".")
    return Fraction(s)
for L in LANGS:
    for line in open(sys.argv[2] % L, encoding="utf-8"):
        u = json.loads(line)
        t = norm(u["text"])
        for m in PAT.finditer(t):
            K, sg, C = val(m.group(1)), m.group(2), val(m.group(3))
            exp = K - Fraction(27315, 100)
            got = -C if sg else C
            if abs(got - exp) >= 1:
                kind = "SIGN" if (-got == exp) else "VALUE"
                if kind == "SIGN" and not sg and t[max(0, m.start(3) - 3):m.start(3)].strip().endswith(("-", "–")):
                    continue
                print(L, u["pos"], kind, "%s K -> expected %s °C, text says %s%s °C" % (float(K), float(exp), "-" if sg else "", float(C)), "|", t[max(0, m.start() - 20):m.end() + 5])
