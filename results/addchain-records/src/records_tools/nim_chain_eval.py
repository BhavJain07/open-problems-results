"""Evaluate Constantine `{.addchain.}` Nim procs as exponent arithmetic (reads text only).
Ops: X .square(Y) | X .prod(Y, Z) | r.square(Y) | r.square_repeated(k) | r *= Y | r.prod(Y,Z)."""
import re, sys
def run(path):
    lines = open(path).read().splitlines()
    out, env, S, M, on, name = [], {}, 0, 0, False, None
    for l in lines + ["func end"]:
        m = re.match(r"func (\w+)\*?\(r: var Fp\[\w+\], a: Fp\[\w+\]\) \{\.addchain\.\}", l)
        if l.startswith("func ") or l.startswith("proc "):
            if on: out.append((name, env.get("r"), S, M))
            on = bool(m); name = m.group(1) if m else None
            env, S, M = {"a": 1}, 0, 0
            continue
        if not on: continue
        s = l.split("#")[0].strip()
        if not s: continue
        if (mm := re.match(r"(\w+)\s*\.square\((\w+)\)$", s)): env[mm.group(1)] = 2 * env[mm.group(2)]; S += 1
        elif (mm := re.match(r"(\w+)\s*\.square_repeated\((\d+)\)$", s)): env[mm.group(1)] <<= int(mm.group(2)); S += int(mm.group(2))
        elif (mm := re.match(r"(\w+)\s*\.square\(\)$", s)): env[mm.group(1)] *= 2; S += 1
        elif (mm := re.match(r"(\w+)\s*\.prod\((\w+),\s*(\w+)\)$", s)): env[mm.group(1)] = env[mm.group(2)] + env[mm.group(3)]; M += 1
        elif (mm := re.match(r"(\w+)\s*\.prod\((\w+)\)$", s)) or (mm := re.match(r"(\w+)\s*\*=\s*(\w+)$", s)): env[mm.group(1)] += env[mm.group(2)]; M += 1
        elif re.match(r"(var|\w+\s*\{\.noInit\.\}|let )", s): continue
        else: print("?", s, file=sys.stderr)
    return out
if __name__ == "__main__":
  for p in sys.argv[1:]:
    for name, e, S, M in run(p):
      print(p.split("/")[-1], name, hex(e) if e else None, S, M, S + M)
