"""Dictionary-scale forward-collision search for liblouis UEB grade 2.
Usage: python collide_words.py OUT.json
Word sources: wordfreq 'large' English list, /usr/share/dict/words,
and the words of liblouis' own en-ueb-g2 dictionary harness."""
import sys, json, re, collections, os
sys.path.insert(0, os.path.dirname(__file__)); import lou
from wordfreq import top_n_list

ROOT = lou.ROOT
words = set()
for w in top_n_list("en", 10**6, wordlist="large"):
    words.add(w)
with open("/usr/share/dict/words") as f:
    for line in f:
        words.add(line.strip())
harness = {}
with open(os.path.join(ROOT, "src-liblouis/tests/braille-specs/en-ueb-g2-dictionary_harness.yaml")) as f:
    for line in f:
        m = re.match(r'\s*- \["?(.*?)"?, ([⠀-⣿]+)(, xfail: \{(.*)\})?\]', line)
        if m:
            harness[m.group(1)] = (m.group(2), m.group(4))
words |= set(harness)
words |= {w.lower() for w in list(words)}
words.discard("")
words = sorted(words)
print("words", len(words), "harness", len(harness), file=sys.stderr)
groups = collections.defaultdict(list)
for w in words:
    groups[lou.fwd(w)].append(w)
coll = {b: ws for b, ws in groups.items() if len(ws) > 1}
json.dump({"version": lou.version(), "nwords": len(words), "collisions": coll,
           "harness_mismatch": {w: [e, lou.fwd(w), x] for w, (e, x) in harness.items() if lou.fwd(w) != e}},
          open(sys.argv[1], "w"), ensure_ascii=False, indent=0)
print("collision groups", len(coll), file=sys.stderr)
