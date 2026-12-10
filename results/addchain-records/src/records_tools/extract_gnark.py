"""Extract addchain comment blocks from gnark-crypto element_exp.go (reads file as text only)."""
import re
import sys

def extract(path):
    lines = open(path).read().splitlines()
    out = []
    i = 0
    while i < len(lines):
        m = re.match(r"// (\w+) is equivalent to z\.Exp\(x, ([0-9a-f]+)\)", lines[i])
        if m:
            name, hexe = m.group(1), m.group(2)
            j = i
            while "addition chain:" not in lines[j]:
                j += 1
            start = j
            k = j + 1
            chain = []
            while "Operations:" not in lines[k]:
                s = lines[k].lstrip("\t ").removeprefix("//").strip()
                if s:
                    chain.append(s)
                k += 1
            ops = re.search(r"Operations: (\d+) squares (\d+) multiplies", lines[k])
            # line numbers (1-based) of function declaration
            f = i
            while not lines[f].startswith("func"):
                f += 1
            end = f
            while lines[end] != "}":
                end += 1
            out.append(dict(name=name, hex=hexe, acc="\n".join(chain), S=int(ops.group(1)), M=int(ops.group(2)),
                            doc_line=i + 1, chain_lines=(start + 1, k + 1), func_lines=(f + 1, end + 1)))
            i = k
        i += 1
    return out

if __name__ == "__main__":
    sys.path.insert(0, __file__.rsplit("/", 1)[0])
    from acc_eval import evaluate
    for p in sys.argv[1:]:
        for d in extract(p):
            e, S, M = evaluate(d["acc"])
            print(p.split("/")[-1], d["name"], d["hex"], e == int(d["hex"], 16), S, M, (d["S"], d["M"]), d["chain_lines"], d["func_lines"])
