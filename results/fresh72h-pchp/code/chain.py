# Test whether "chain" PCHPs (traverse whole cycles one after another) always exist.
import sys, itertools
import cegar
def find_chain(n, col, cycles):
    # cycles: list of vertex sequences [('a',i),('b',j),...] cyclic
    def c(x, y):
        if x[0] == 'a': return col[x[1]][y[1]]
        return col[y[1]][x[1]]
    def paths_of(C):
        L = len(C); res = []
        for i in range(L):
            for d in (1, -1):
                seq = [C[(i + d*t) % L] for t in range(L)]
                res.append(seq)
        return res
    r = len(cycles)
    opts = [paths_of(C) for C in cycles]
    def ok(seq):
        return all(c(seq[t], seq[t+1]) != c(seq[t+1], seq[t+2]) for t in range(len(seq)-2))
    def rec(used, path):
        if len(used) == r: return path
        for j in range(r):
            if j in used: continue
            for s in opts[j]:
                if path and path[-1][0] == s[0][0]: continue
                if path:
                    if len(path) >= 2 and c(path[-2], path[-1]) == c(path[-1], s[0]): continue
                    if c(path[-1], s[0]) == c(s[0], s[1]): continue
                res = rec(used | {j}, path + s)
                if res: return res
        return None
    p = rec(frozenset(), [])
    if p is None: return None
    edges = []
    for t in range(len(p)-1):
        x, y = p[t], p[t+1]
        edges.append((x[1], y[1]) if x[0] == 'a' else (y[1], x[1]))
    return edges
def mk_cycles(parts):
    s = 0; cyc = []
    for p in parts:
        C = []
        for t in range(p):
            C += [('a', s+t), ('b', s+t)]
        cyc.append(C); s += p
    return cyc
if __name__ == '__main__':
    n = int(sys.argv[1]); k = int(sys.argv[2]); parts = list(map(int, sys.argv[3].split(',')))
    cyc = mk_cycles(parts)
    cegar.find_pchp_orig = cegar.find_pchp
    cegar.find_pchp = lambda n_, col: find_chain(n_, col, cyc)
    col = cegar.run(n, k, parts)
    if col: print('general PCHP:', cegar.find_pchp_orig(n, col))
