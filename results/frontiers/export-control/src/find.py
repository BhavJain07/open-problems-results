"""find.py TAG LANG SUBSTRING : print (pos, context) of every unit containing SUBSTRING."""
import sys, json
tag, L, s = sys.argv[1], sys.argv[2], sys.argv[3]
n = 0
for line in open("work/%s_%s.jsonl" % (tag, L), encoding="utf-8"):
    u = json.loads(line)
    i = u["text"].find(s)
    if i >= 0:
        n += 1
        print("  %s %s %s | ...%s..." % (tag, L, u["pos"], u["text"][max(0, i - 80): i + len(s) + 60]))
print("  [%s %s %r] %d hit(s)" % (tag, L, s, n))
