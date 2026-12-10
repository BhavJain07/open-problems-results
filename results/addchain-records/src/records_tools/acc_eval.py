"""Evaluate an addchain 'acc' program: returns (exponent, S, M).

Grammar (addchain acc):  stmt := name '=' expr | 'return' expr
  expr  := shift ('+' shift)*          ; each '+' = 1 multiplication
  shift := unary ('<<' INT)*           ; '<< k' = k squarings
  unary := INT '*' unary  (INT must be 2: doubling = 1 squaring) | atom
  atom  := '1' | name | '(' expr ')'
Names are only lookups (free). Literal '1' is the base element (free).
"""
import re
import sys

TOK = re.compile(r"\s*(<<|[()+*=]|[A-Za-z_][A-Za-z_0-9]*|\d+)")


def tokenize(s):
    s = s.strip()
    out, i = [], 0
    while i < len(s):
        m = TOK.match(s, i)
        if not m:
            raise SyntaxError(f"bad token at {s[i:]!r}")
        out.append(m.group(1))
        i = m.end()
    return out


class P:
    def __init__(self, toks, env):
        self.t, self.i, self.env = toks, 0, env
        self.S = self.M = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def eat(self, x=None):
        tok = self.peek()
        if x is not None and tok != x:
            raise SyntaxError(f"expected {x} got {tok}")
        self.i += 1
        return tok

    def expr(self):
        v = self.shift()
        while self.peek() == "+":
            self.eat()
            v = v + self.shift()
            self.M += 1
        return v

    def shift(self):
        v = self.unary()
        while self.peek() == "<<":
            self.eat()
            k = int(self.eat())
            v <<= k
            self.S += k
        return v

    def unary(self):
        tok = self.peek()
        if tok and tok.isdigit() and self.i + 1 < len(self.t) and self.t[self.i + 1] == "*":
            c = int(self.eat()); self.eat("*")
            if c != 2:
                raise SyntaxError("only 2*x supported")
            v = self.unary()
            self.S += 1
            return 2 * v
        return self.atom()

    def atom(self):
        tok = self.eat()
        if tok == "(":
            v = self.expr(); self.eat(")")
            return v
        if tok == "1":
            return 1
        if tok in self.env:
            return self.env[tok]
        raise NameError(tok)


def evaluate(text):
    env, S, M, ret = {}, 0, 0, None
    for raw in text.splitlines():
        line = raw.split("//")[0].split("#")[0].strip()
        if not line:
            continue
        toks = tokenize(line)
        if toks[0] == "return":
            p = P(toks[1:], env)
            ret = p.expr()
        else:
            name = toks[0]
            assert toks[1] == "=", line
            p = P(toks[2:], env)
            env[name] = p.expr()
        if p.i != len(p.t):
            raise SyntaxError(f"trailing tokens in {line!r}")
        S += p.S; M += p.M
        if toks[0] != "return" and re.fullmatch(r"_[01]+", toks[0]):
            assert env[toks[0]] == int(toks[0][1:], 2), f"name/value mismatch {toks[0]}"
    return ret, S, M


if __name__ == "__main__":
    for f in sys.argv[1:]:
        e, S, M = evaluate(open(f).read())
        print(f, hex(e), "S=", S, "M=", M, "total=", S + M)
