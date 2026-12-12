"""Round-trip analysis: back(fwd(w)) vs w over the dictionary word list.
Classes:
  T  typographic: differs only in apostrophe/quote glyphs (’ vs ')
  C  collision: t = back(fwd(w)) != w but fwd(t) == fwd(w)  (forward non-injective)
  B  back-translation error: fwd(t) != fwd(w)  (braille was unambiguous for liblouis' own
     forward map but the back-translator chose a string that does not translate back)
  K  case only: t.lower() == w.lower(), fwd(t) != fwd(w)
Usage: python roundtrip.py OUT.json"""
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__)); import lou
from wordfreq import zipf_frequency

words = json.load(open(os.path.join(lou.ROOT, "data/wordlist.json")))
norm = lambda s: s.replace("’", "'").replace("‘", "'")
res = collections.defaultdict(list)
n = 0
for w in words:
    n += 1
    b = lou.fwd(w)
    t = lou.back(b)
    if t == w:
        continue
    if norm(t) == norm(w):
        cls = "T"
    else:
        b2 = lou.fwd(t)
        if b2 == b:
            cls = "C"
        elif t.lower() == w.lower():
            cls = "K"
        else:
            cls = "B"
    res[cls].append([w, b, t, zipf_frequency(w, "en")])
summary = {k: len(v) for k, v in res.items()}
for v in res.values():
    v.sort(key=lambda r: -r[3])
json.dump({"version": lou.version(), "n": n, "summary": summary, "classes": res},
          open(sys.argv[1], "w"), ensure_ascii=False, indent=0)
print(n, summary, file=sys.stderr)
