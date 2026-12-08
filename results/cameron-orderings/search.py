#!/usr/bin/env python3
"""Enumerate compatible orderings of V_n(q) up to GL(n,q).

A total order on V = F_q^n is compatible if for any two subspaces of equal
dimension the order-preserving bijection between them is linear.

Facts used (proved in RESULT.md):
  * GL(n,q) acts freely on compatible orders (an order automorphism of a
    finite chain is trivial), so  #orders = |GL(n,q)| * #orbits.
  * An order on V_n is compatible iff every hyperplane carries the same
    order type t, where t is a compatible order type on V_{n-1}.
  * Canonical orbit representative: the greedy basis (first n linearly
    independent vectors in increasing order) is e_1,...,e_n.

Types are stored as sequences of vectors (the order from smallest to largest).
Usage: search.py q nmax   (q prime or 4)
"""
import sys

def field(q):
    if q in (2, 3, 5, 7, 11, 13):
        add = [[(a + b) % q for b in range(q)] for a in range(q)]
        mul = [[(a * b) % q for b in range(q)] for a in range(q)]
    elif q == 4:  # GF(4) = {0,1,w,w^2}, encoded 0,1,2,3 ; addition is xor
        add = [[a ^ b for b in range(4)] for a in range(4)]
        log = {1: 0, 2: 1, 3: 2}; exp = [1, 2, 3]
        mul = [[0 if a == 0 or b == 0 else exp[(log[a] + log[b]) % 3]
                for b in range(4)] for a in range(4)]
    else:
        raise ValueError(q)
    return add, mul

class Space:
    def __init__(self, q, n):
        self.q, self.n = q, n
        self.N = q ** n
        add, mul = field(q)
        self.fadd, self.fmul = add, mul
        self.vec = [tuple((x // q ** i) % q for i in range(n)) for x in range(self.N)]
        enc = lambda v: sum(c * q ** i for i, c in enumerate(v))
        self.enc = enc
        self.add = [[enc(tuple(add[a][b] for a, b in zip(self.vec[x], self.vec[y])))
                     for y in range(self.N)] for x in range(self.N)]
        self.smul = [[enc(tuple(mul[c][a] for a in self.vec[x])) for x in range(self.N)]
                     for c in range(q)]
        # hyperplanes: normal vectors up to scalars (first nonzero coord = 1)
        normals = []
        for a in range(1, self.N):
            v = self.vec[a]
            first = next(c for c in v if c)
            if first == 1:
                normals.append(v)
        self.hyper = []
        for a in normals:
            members = []
            for x in range(self.N):
                s = 0
                for ai, xi in zip(a, self.vec[x]):
                    s = add[s][mul[ai][xi]]
                if s == 0:
                    members.append(x)
            self.hyper.append(members)
        self.hyp_of = [[h for h, mem in enumerate(self.hyper) if x in mem]
                       for x in range(self.N)]
        self.e = [q ** i for i in range(n)]

    def span_add(self, spanset, y):
        """span(S) U ... given spanset (python set) and new vector y."""
        new = set(spanset)
        for s in spanset:
            for c in range(1, self.q):
                new.add(self.add[s][self.smul[c][y]])
        return new

def relations(sp, seq):
    """For a sequence of vectors in space sp, return per position m:
    None if seq[m] is independent of seq[:m], else a tuple of coefficients
    w.r.t. the greedy basis of seq[:m]."""
    rel = []
    basis = []
    # map span element -> coefficient tuple
    coords = {0: ()}
    for y in seq:
        if y in coords:
            c = coords[y]
            rel.append(c + (0,) * (len(basis) - len(c)))
        else:
            rel.append(None)
            basis.append(y)
            k = len(basis)
            newc = {}
            for s, cs in coords.items():
                cs = cs + (0,) * (k - 1 - len(cs))
                for a in range(sp.q):
                    newc[sp.add[s][sp.smul[a][y]]] = cs + (a,)
            coords = newc
    return rel

def extend(sp, t_rel, out, limit=None):
    """All orbit representatives of orders on sp whose every hyperplane has
    the type with relation list t_rel. Appends sequences to out."""
    N = sp.N
    H = len(sp.hyper)
    used = [False] * N
    seq = []
    hbasis = [[] for _ in range(H)]   # greedy basis of the hyperplane's prefix
    hcount = [0] * H
    hspan = [{0} for _ in range(H)]
    gspan = [{0}]  # global span stack
    dim = [0]

    def combo(basis, c):
        v = 0
        for b, a in zip(basis, c):
            if a:
                v = sp.add[v][sp.smul[a][b]]
        return v

    def ok(y):
        for h in sp.hyp_of[y]:
            r = t_rel[hcount[h]]
            if r is None:
                if y in hspan[h]:
                    return False
            else:
                if combo(hbasis[h], r) != y:
                    return False
        return True

    def rec():
        if len(seq) == N:
            out.append(tuple(seq))
            return limit is not None and len(out) >= limit
        cands = [y for y in gspan[-1] if not used[y]]
        if dim[0] < sp.n:
            cands.append(sp.e[dim[0]])
        for y in cands:
            if not ok(y):
                continue
            # apply
            used[y] = True
            seq.append(y)
            saved = []
            for h in sp.hyp_of[y]:
                hcount[h] += 1
                if t_rel[hcount[h] - 1] is None:
                    saved.append((h, hspan[h]))
                    hbasis[h].append(y)
                    hspan[h] = sp.span_add(hspan[h], y)
            newdim = y not in gspan[-1]
            if newdim:
                gspan.append(sp.span_add(gspan[-1], y))
                dim[0] += 1
            stop = rec()
            if newdim:
                gspan.pop(); dim[0] -= 1
            for h, s in saved:
                hspan[h] = s
                hbasis[h].pop()
            for h in sp.hyp_of[y]:
                hcount[h] -= 1
            seq.pop(); used[y] = False
            if stop:
                return True
        return False
    rec()

def to_rel_types(q, k, seqs):
    sp = Space(q, k)
    return [relations(sp, s) for s in seqs]

def main():
    q = int(sys.argv[1]); nmax = int(sys.argv[2])
    # V_0: single type (the zero vector); its relation list is [()]
    types_rel = [[()]]
    for n in range(1, nmax + 1):
        sp = Space(q, n)
        newseqs = []
        per = []
        for tr in types_rel:
            before = len(newseqs)
            extend(sp, tr, newseqs)
            per.append(len(newseqs) - before)
        gl = 1
        for i in range(n):
            gl *= q ** n - q ** i
        nz = sum(1 for x in per if x)
        print(f"q={q} n={n}: orbits={len(newseqs)}  orders={len(newseqs)*gl}  "
              f"(types of V_{n-1} that extend: {nz}/{len(per)}; multiplicities {sorted(set(per))})",
              flush=True)
        types_rel = [relations(sp, s) for s in newseqs]
        if not newseqs:
            break

if __name__ == "__main__":
    main()
