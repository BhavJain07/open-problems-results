"""Print the dictionary values (d* lines) of a dsa2 acc output, one hex per line (for dsa2 init)."""
import sys
from chainlib import eval_acc
lines = [l for l in open(sys.argv[1]).read().splitlines() if not l.startswith("BEST")]
prog = []
for l in lines:
    prog.append(l)
    name = l.split("=")[0].strip()
    if name.startswith("d"):
        v, _, _ = eval_acc("\n".join(prog) + f"\nreturn {name}\n")
        print(hex(v))
