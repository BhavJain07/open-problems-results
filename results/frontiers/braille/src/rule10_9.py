"""Independent checker for UEB Rules 10.9.7-10.9.9 (grade 1 indicators that
prevent a letters-sequence being read as a shortform), applied to liblouis
forward translations of standing-alone tokens.

reading(braille) returns the shortform readings a UEB reader is told to make
by Rules 10.9.1, 10.9.3 and 10.9.5 (absent a grade 1 indicator); a token is a
violation if liblouis' braille admits such a reading that the print does not
contain."""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(__file__)); import lou

SF = {}
for line in open(os.path.join(lou.ROOT, "data/shortforms_rulebook.txt")):
    b, w = line.split()
    SF[b] = w
INV = {w: b for b, w in SF.items()}
C_INITIAL = ["blind", "first", "friend", "good", "letter", "little", "quick"]  # 10.9.3(c)
ANYWHERE = ["braille", "great"]                                              # 10.9.3(a)
CHILDREN = "children"                                                        # 10.9.3(b)
NO_S = {"about", "almost", "him"}                                            # 10.9.5 exceptions
# cells whose print reading begins with a vowel or y (a e i o u y, ar ed er ou ow en in ing ea and of)
VOWELISH = set("⠁⠑⠊⠕⠥⠽⠜⠫⠻⠳⠪⠢⠔⠬⠂⠯⠷")
CAP, G1 = "⠠", "⠰"
# two-cell signs whose print begins with a vowel: initial-letter contractions
# (ever, one, under, ought, upon) and final-letter groupsigns (ance, ence, ong,
# ound, ount, ity)
VOWEL2 = {"⠐⠑", "⠐⠕", "⠐⠥", "⠐⠳", "⠘⠥", "⠨⠑", "⠰⠑", "⠰⠛", "⠨⠙", "⠨⠞", "⠰⠽"}
ACCENT = set("⠌⠡⠩⠻⠒⠫⠯⠖⠬")  # second cell of a ⠘-modifier (acute, grave, ...)

def next_vowelish(c, i):
    """Does the print represented from cell i of c begin with a vowel or y?"""
    if i >= len(c):
        return False
    if c[i:i + 2] in VOWEL2:
        return True
    if c[i] == "⠘" and i + 1 < len(c) and c[i + 1] in ACCENT:
        return next_vowelish(c, i + 2)          # accented letter: look at the letter
    if c[i] in "⠐⠘⠸⠨⠰":
        return False
    return c[i] in VOWELISH

def strip_caps(b):
    return b.replace(CAP, "")

def readings(b):
    """Shortform readings forced on a standing-alone token b (unicode braille, no spaces)."""
    out = []
    if b.startswith(G1):           # any grade 1 indicator at start blocks the reading
        return out
    c = strip_caps(b)
    # 10.9.1 / 10.9.5: whole token is a shortform, +s, +'s
    if c in SF:
        out.append(("10.9.7", SF[c]))
    elif c.endswith("⠎") and c[:-1] in SF and SF[c[:-1]] not in NO_S:
        out.append(("10.9.7", SF[c[:-1]] + "s"))
    elif c.endswith("⠄⠎") and c[:-2] in SF:
        out.append(("10.9.7", SF[c[:-2]] + "'s"))
    # 10.9.3(c) + 10.9.8: begins the word, followed by a non-vowel cell
    for w in C_INITIAL:
        s = INV[w]
        if c.startswith(s) and len(c) > len(s) and not next_vowelish(c, len(s)):
            rest = c[len(s):]
            if rest in ("⠎", "⠄⠎"):
                continue  # covered by 10.9.5 above
            out.append(("10.9.8", w + "…"))
    # 10.9.3(a) and (b) anywhere + 10.9.8 / 10.9.9
    for w in ANYWHERE:
        for m in re.finditer(INV[w], c):
            out.append(("10.9.8" if m.start() == 0 else "10.9.9", "…" + w + "…"))
    for m in re.finditer(INV[CHILDREN], c):
        if not next_vowelish(c, m.end()):
            if m.start() == 0 and m.end() == len(c):
                continue  # the wordsign itself, 10.9.7 above
            out.append(("10.9.8" if m.start() == 0 else "10.9.9", "…" + CHILDREN + "…"))
    return out

def violations(p, b=None):
    """Readings of fwd(p) not supported by the print p."""
    if b is None:
        b = lou.fwd(p)
    if b.startswith("⠰⠰") or b.startswith(G1):
        return b, []
    low = p.lower()
    bad = []
    for rule, r in readings(b):
        if rule == "10.9.7":
            ok = low == r or low == r.replace("'", "’")
        elif r.endswith("…") and not r.startswith("…"):
            ok = low.startswith(r[:-1])
        else:
            w = r.strip("…")
            ok = w in low
        if not ok:
            bad.append((rule, r))
    return b, bad

if __name__ == "__main__":
    for w in sys.argv[1:]:
        print(w, *violations(w))
