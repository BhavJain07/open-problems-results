"""Dictionary-scale collision search along shortforms (any length).
For each dictionary word W and each shortform word w occurring in W, replace
one occurrence of w by the print letters of its braille cells (e.g. great ->
grt) to get P, and conversely expand an abbreviation occurring in a dictionary
word P to get W.  Report pairs with fwd(P) == fwd(W), P != W.
Usage: python collide_sf.py OUT.json"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(__file__)); import lou
from wordfreq import zipf_frequency

CELL = {c: chr(ord("a") + i) for i, c in enumerate("⠁⠃⠉⠙⠑⠋⠛⠓⠊⠚⠅⠇⠍⠝⠕⠏⠟⠗⠎⠞⠥⠧⠭⠽⠵")}
CELL["⠺"] = "w"
CELL.update({"⠆": "be", "⠒": "con", "⠌": "st", "⠡": "ch", "⠩": "sh", "⠹": "th",
             "⠳": "ou", "⠻": "er", "⠮": "the"})
SF = {}
for line in open(os.path.join(lou.ROOT, "data/shortforms_rulebook.txt")):
    b, w = line.split()
    ab = "one" + CELL[b[2:]] if b.startswith("⠐⠕") else "".join(CELL[c] for c in b)
    SF[w] = ab
words = [w for w in json.load(open(os.path.join(lou.ROOT, "data/wordlist.json")))
         if re.fullmatch(r"[a-z]+", w)]
wset = set(words)
pairs = {}
def test(P, W, how):
    if P == W or (P, W) in pairs:
        return
    b = lou.fwd(W)
    if lou.fwd(P) == b:
        pairs[(P, W)] = (b, how, P in wset, W in wset)
for X in words:
    for w, ab in SF.items():
        for m in re.finditer(w, X):
            test(X[:m.start()] + ab + X[m.end():], X, "abbreviate")
        for m in re.finditer(ab, X):
            test(X, X[:m.start()] + w + X[m.end():], "expand")
out = [{"print": P, "other": W, "braille": b, "how": how, "print_in_dict": a,
        "other_in_dict": c, "zipf_print": zipf_frequency(P, "en"), "zipf_other": zipf_frequency(W, "en")}
       for (P, W), (b, how, a, c) in pairs.items()]
out.sort(key=lambda r: -(r["zipf_print"] + r["zipf_other"]))
json.dump({"version": lou.version(), "shortform_abbrev": SF, "pairs": out},
          open(sys.argv[1], "w"), ensure_ascii=False, indent=0)
print("pairs", len(out), "both in dict", sum(r["print_in_dict"] and r["other_in_dict"] for r in out), file=sys.stderr)
