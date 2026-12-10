"""Addition-chain utilities: acc parser/evaluator, chain builder, acc and Lean emitters.

A chain is a list of ops; op ("dbl", i) or ("add", i, j) over values with values[0] = 1.
S = number of dbl ops, M = number of add ops.
"""
import re

TOK = re.compile(r"\s*(<<|[()+*=]|[A-Za-z_][A-Za-z_0-9]*|\d+)")


def _tok(s):
    out, i, s = [], 0, s.strip()
    while i < len(s):
        m = TOK.match(s, i)
        if not m:
            raise SyntaxError(s[i:])
        out.append(m.group(1))
        i = m.end()
    return out


def eval_acc(text):
    """Independent evaluator of addchain's acc language. Returns (value, S, M).
    Each '<< k' costs k squarings, '2*x' one squaring, '+' one multiplication."""
    env, cnt = {}, [0, 0]

    def parse(toks):
        pos = [0]

        def peek():
            return toks[pos[0]] if pos[0] < len(toks) else None

        def eat(x=None):
            t = peek()
            assert x is None or t == x, (x, t)
            pos[0] += 1
            return t

        def expr():
            v = shift()
            while peek() == "+":
                eat(); v = v + shift(); cnt[1] += 1
            return v

        def shift():
            v = unary()
            while peek() == "<<":
                eat(); k = int(eat()); v <<= k; cnt[0] += k
            return v

        def unary():
            t = peek()
            if t and t.isdigit() and pos[0] + 1 < len(toks) and toks[pos[0] + 1] == "*":
                c = int(eat()); eat("*"); assert c == 2
                v = unary(); cnt[0] += 1
                return 2 * v
            return atom()

        def atom():
            t = eat()
            if t == "(":
                v = expr(); eat(")"); return v
            if t == "1":
                return 1
            return env[t]
        v = expr()
        assert pos[0] == len(toks), toks[pos[0]:]
        return v

    result = None
    for line in text.splitlines():
        line = line.split("//")[0].strip()
        if not line:
            continue
        toks = _tok(line)
        if toks[0] == "return":
            result = parse(toks[1:])
        else:
            assert toks[1] == "="
            env[toks[0]] = parse(toks[2:])
    return result, cnt[0], cnt[1]


def run_ops(ops):
    vals = [1]
    for op in ops:
        if op[0] == "dbl":
            vals.append(2 * vals[op[1]])
        else:
            vals.append(vals[op[1]] + vals[op[2]])
    return vals


def cost(ops):
    S = sum(1 for o in ops if o[0] == "dbl")
    return S, len(ops) - S


class Builder:
    """Builds a chain as ops while tracking values; supports a two-level (prefix + Horner) layout."""

    def __init__(self):
        self.ops, self.vals, self.idx = [], [1], {1: 0}
        self.names = {0: "1"}
        self.lines = []  # acc lines

    def _push(self, op, v):
        self.ops.append(op)
        self.vals.append(v)
        k = len(self.vals) - 1
        self.idx.setdefault(v, k)
        return k

    def dbl(self, i):
        return self._push(("dbl", i), 2 * self.vals[i])

    def add(self, i, j):
        return self._push(("add", i, j), self.vals[i] + self.vals[j])


def build_two_level(prefix, horner, top):
    """prefix: sorted values incl. 1 (each v>1 is a sum of two smaller members).
    horner: list of (v, s) from the bottom, or ('D',) for a pure doubling; top: terminal value.
    Returns (ops, acc_text)."""
    B = Builder()
    pset = set(prefix)
    acc = []
    nm = {1: "1"}
    for v in sorted(prefix):
        if v == 1:
            continue
        if v % 2 == 0 and v // 2 in pset:
            B.dbl(B.idx[v // 2])
            nm[v] = "_" + bin(v)[2:]
            acc.append(f"{nm[v]} = 2*{nm[v // 2]}")
            continue
        for a in sorted(prefix):
            b = v - a
            if b < a:
                raise ValueError(f"{v} not derivable")
            if b in pset and b < v:
                B.add(B.idx[a], B.idx[b])
                nm[v] = "_" + bin(v)[2:]
                acc.append(f"{nm[v]} = {nm[a]} + {nm[b]}")
                break
    # Horner pass, top-down
    cur = B.idx[top]
    expr = nm[top]
    steps = list(reversed(horner))
    nterm = 0
    k = 0
    for st in steps:
        if st[0] == "D":
            cur = B.dbl(cur)
            expr = f"2*({expr})" if not expr.isidentifier() and expr != "1" else f"2*{expr}"
            continue
        v, s = st
        for _ in range(s):
            cur = B.dbl(cur)
        cur = B.add(cur, B.idx[v])
        expr = f"{expr} << {s} + {nm[v]}" if nterm == 0 else f"({expr}) << {s} + {nm[v]}"
        nterm += 1
        if nterm == 3:
            k += 1
            acc.append(f"i{k} = {expr}")
            expr, nterm = f"i{k}", 0
    acc.append(f"return {expr}")
    return B.ops, "\n".join(acc) + "\n"


def parse_dpsa(out):
    prefix = horner = top = None
    best = None
    for line in out.splitlines():
        p = line.split()
        if not p:
            continue
        if p[0] == "BEST":
            best = int(p[1])
        elif p[0] == "PREFIX":
            prefix = [int(x) for x in p[1:]]
        elif p[0] == "HORNER":
            horner = []
            for x in p[1:]:
                if x == "D":
                    horner.append(("D",))
                elif x.startswith("T"):
                    top = int(x[1:])
                else:
                    a, b = x.split(":")
                    horner.append((int(a), int(b)))
    return best, prefix, horner, top


def acc_to_ops(text):
    """Compile an acc program to explicit ops (for Lean emission)."""
    B = Builder()
    env = {}

    def parse(toks):
        pos = [0]

        def peek():
            return toks[pos[0]] if pos[0] < len(toks) else None

        def eat():
            pos[0] += 1
            return toks[pos[0] - 1]

        def expr():
            i = shift()
            while peek() == "+":
                eat(); j = shift(); i = B.add(i, j)
            return i

        def shift():
            i = unary()
            while peek() == "<<":
                eat(); k = int(eat())
                for _ in range(k):
                    i = B.dbl(i)
            return i

        def unary():
            t = peek()
            if t and t.isdigit() and pos[0] + 1 < len(toks) and toks[pos[0] + 1] == "*":
                eat(); eat()
                return B.dbl(unary())
            return atom()

        def atom():
            t = eat()
            if t == "(":
                i = expr(); eat(); return i
            if t == "1":
                return 0
            return env[t]
        return expr()

    res = None
    for line in text.splitlines():
        line = line.split("//")[0].strip()
        if not line:
            continue
        toks = _tok(line)
        if toks[0] == "return":
            res = parse(toks[1:])
        else:
            env[toks[0]] = parse(toks[2:])
    return B.ops, res
