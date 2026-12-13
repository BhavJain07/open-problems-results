import sys, re
env = {}; S = M = 0; last = None
def tok(s): return re.findall(r'<<|\d+|[A-Za-z_][A-Za-z_0-9]*|[()+*]', s)
def parse(ts):
    pos = [0]
    def peek(): return ts[pos[0]] if pos[0] < len(ts) else None
    def nxt(): pos[0] += 1; return ts[pos[0]-1]
    def factor():
        global S
        t = nxt()
        if t == '(':
            v = expr(); assert nxt() == ')'; return v
        if t == '2' and peek() == '*':
            nxt(); S += 1; return 2 * factor()
        if t == '1': return 1
        return env[t]
    def term():
        global S
        v = factor()
        while peek() == '<<':
            nxt(); k = int(nxt()); S += k; v <<= k
        return v
    def expr():
        global M
        v = term()
        while peek() == '+':
            nxt(); v += term(); M += 1
        return v
    v = expr(); assert pos[0] == len(ts); return v
for line in open(sys.argv[1]):
    line = line.split('#')[0].strip()
    if not line: continue
    if line.startswith('return'):
        last = parse(tok(line[6:])); continue
    name, e = line.split('=', 1)
    env[name.strip()] = last = parse(tok(e))
q = (1 << 446) - 13818066809895115352007386748515426880336692474882178609894547503885
print("S", S, "M", M, "len", S + M, "== q-2:", last == q - 2)
