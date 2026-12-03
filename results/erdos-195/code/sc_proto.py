"""Prototype: greedy construction of an omega-listing of Z satisfying the
'symmetric-centre' sufficient condition (SC):

  designation delta(k, x mod 2^k) in {0,1}; x is a CENTRE at level k iff bit_k(x) == delta.
  SC: for every placed x and every level k at which x is a centre, the set of
      earlier elements y with v2(y-x) == k is symmetric about x.

SC implies no monotone 4AP (see WRITEUP).  Here we only explore whether a greedy
'place the dependency closure first' strategy terminates.
"""
import sys

def v2(n):
    n = abs(n)
    return (n & -n).bit_length() - 1

def bit(x, k):
    return (x >> k) & 1  # python ints: 2-adic for negatives

def make_delta(kind):
    if kind == 'alt':
        return lambda k, x: k & 1
    if kind == 'alt1':
        return lambda k, x: 1 - (k & 1)
    if kind == 'zero':
        return lambda k, x: 0
    if kind == 'one':
        return lambda k, x: 1
    raise ValueError

def needs(t, B, delta):
    out = []
    for y in B:
        k = v2(t - y)
        if bit(t, k) == delta(k, t):
            z = 2 * t - y
            if z not in B:
                out.append(z)
    return out

def run(kind, N, cap):
    delta = make_delta(kind)
    B = set(); W = []
    sys.setrecursionlimit(100000)
    def place(t, depth):
        if len(W) > cap or abs(t) > 10**12:
            raise RuntimeError('blowup')
        while True:
            nd = needs(t, B, delta)
            if not nd:
                B.add(t); W.append(t); return
            z = min(nd, key=lambda z: (abs(z - t), abs(z)))
            place(z, depth + 1)
    order = [0]
    for i in range(1, N + 1):
        order += [i, -i]
    for t in order:
        if t not in B:
            try:
                place(t, 0)
            except RuntimeError as e:
                print(kind, 'failed at target', t, 'len', len(W), 'maxabs', max(map(abs, W)) if W else 0)
                return W
    print(kind, 'covered [-%d,%d]' % (N, N), 'len', len(W), 'maxabs', max(map(abs, W)))
    return W

if __name__ == '__main__':
    kind = sys.argv[1]; N = int(sys.argv[2]); cap = int(sys.argv[3])
    W = run(kind, N, cap)
    print(W[:60])
