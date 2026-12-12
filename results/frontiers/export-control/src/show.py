"""show.py PREFIX POS LANG[,LANG...] [maxchars]: print the aligned unit text."""
import sys, json
pre, pos, langs = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 100000
for L in langs:
    for line in open(pre % L, encoding="utf-8"):
        u = json.loads(line)
        if u["pos"] == pos:
            print("[%s] %s %s\n%s\n" % (L, pos, u["labels"], u["text"][:mx]))
