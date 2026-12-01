#!/usr/bin/env python3
"""Independent checker for split-tree certificates of two-defective QGT.

A state is a multiset of complete bipartite components n:m (one defective on each shore).
Internal node line:   <state> @k --[a1:b1,...]-->   followed by its three children
(outcome 2, outcome 1, outcome 0, in this order) at deeper indentation.
Terminal lines:
  <state> @k [embedded ...]   star forest whose widths fit into distinct rows of Aigner's N(k)
  <state> @k [units]          only unit edges (1:1), count <= 3^k  (Lemma 2.2: any edge-disjoint
                              matching of u <= 3^k edges is solvable; also checked by mass)
  <state> @k [see above]      the same (state,k) was proved earlier in the file
Unit components may be written as 1:1 entries or as a trailing 1:1xU entry.
Children are recomputed from the cut and compared as multisets (orientation-free, zero
components dropped).  Shares no code with the search program.
"""
import sys, re
from math import comb

def Nk(k):
    if k == 0:
        return [1]
    v = [2 ** k]
    for j in range(1, k + 1):
        v += [sum(comb(k, i) for i in range(j, k + 1))] * (2 ** (j - 1))
    return sorted(v, reverse=True)

def parse_state(s):
    comps = []
    for tok in s.split(','):
        if 'x' in tok:            # 1:1xU
            u = int(tok.split('x')[1]); comps += [(1, 1)] * u; continue
        a, b = map(int, tok.split(':'))
        comps.append((a, b))
    return comps

def norm(comps):
    out = []
    for a, b in comps:
        if a == 0 or b == 0:
            continue
        out.append((max(a, b), min(a, b)))
    return tuple(sorted(out, reverse=True))

def children(comps, cut):
    assert len(comps) == len(cut), (comps, cut)
    g2, g0, g1 = [], [], []
    for (n, m), (a, b) in zip(comps, cut):
        assert 0 <= a <= n and 0 <= b <= m, ((n, m), (a, b))
        g2.append((a, b)); g0.append((n - a, m - b))
        g1.append((a, m - b)); g1.append((n - a, b))
    return norm(g2), norm(g1), norm(g0)

def embedded(state, k):
    if any(m != 1 for n, m in state):
        return False
    N = Nk(k)
    w = sorted((n for n, m in state), reverse=True)
    return len(w) <= len(N) and all(x <= y for x, y in zip(w, N))

def check(path):
    lines = [l.rstrip('\n') for l in open(path) if l.strip() and not l.lstrip().startswith('#')]
    rx = re.compile(r'^( *)(\S+) @(\d+) (.*)$')
    parsed = []
    for l in lines:
        m = rx.match(l)
        assert m, l
        parsed.append((len(m.group(1)), parse_state(m.group(2)) if m.group(2) != '0:0' else [], int(m.group(3)), m.group(4)))
    proved = set()
    pos = 0
    def node(i):
        ind, comps, k, rest = parsed[i]
        st = norm(comps)
        mass = sum(n * m for n, m in st)
        assert mass <= 3 ** k, ('mass', st, k)
        if rest.startswith('--['):
            cut = parse_state(rest[3:rest.index(']')])
            assert k >= 1
            exp = children(comps, cut)
            j = i + 1
            got = []
            for t in range(3):
                assert parsed[j][0] > ind, ('child indentation', i)
                got.append(norm(parsed[j][1]))
                assert parsed[j][2] == k - 1, ('child budget', i)
                j = node(j)
            assert tuple(got) == exp, ('children mismatch at line', i + 1, got, exp)
            proved.add((st, k))
            return j
        if '[see above]' in rest:
            assert any(s == st and kk <= k for s, kk in proved), ('unproved reference', st, k)
            return i + 1
        if '[units]' in rest or mass <= 1:
            assert all(c == (1, 1) for c in st)
            proved.add((st, k)); return i + 1
        if '[embedded' in rest:
            assert embedded(st, k), ('bad embedding', st, k)
            proved.add((st, k)); return i + 1
        raise AssertionError(('unaccepted terminal', lines[i]))
    roots = []
    i = 0
    while i < len(parsed):
        roots.append((norm(parsed[i][1]), parsed[i][2]))
        i = node(i)
    return roots

if __name__ == '__main__':
    for p in sys.argv[1:]:
        r = check(p)
        print(p, 'OK roots:', [(','.join(f'{a}:{b}' for a, b in s), k) for s, k in r])
