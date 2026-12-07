#!/usr/bin/env python3
"""Cutting-plane solve of the D4-symmetrised dual of the 5x5 stationary LP for a binary
5-letter word (conventions in sep2.c).  usage: cp2d.py WORD [K]
Writes F_<WORD>_5x5.bin and prints the bound t (an upper bound for C_2(WORD) once verified)."""
import sys, os, subprocess, time
import numpy as np
import highspy

D = os.path.dirname(os.path.abspath(__file__))
TMP = '/tmp/stackab_racer'
NB = 1 << 20


def blk(r, c):
    return 4 * r + c


def tr_apply(B, rowflip, colrev):
    out = np.zeros_like(B)
    for r in range(5):
        for c in range(4):
            r2 = 4 - r if rowflip else r
            c2 = 3 - c if colrev else c
            out |= ((B >> blk(r, c)) & 1) << blk(r2, c2)
    return out


def orbits():
    S = np.arange(NB, dtype=np.int64)
    imgs = [(tr_apply(S, a, b), -1 if b else 1) for a in (0, 1) for b in (0, 1)]
    rep = np.minimum.reduce([im for im, _ in imgs])
    sign = np.zeros(NB, dtype=np.int64); zero = np.zeros(NB, dtype=bool)
    for im, ch in imgs:
        hit = im == rep
        zero |= hit & (sign != 0) & (sign != ch)
        sign = np.where(hit & (sign == 0), ch, sign)
    zero |= np.isin(rep, np.unique(rep[zero]))
    reps = np.unique(rep[~zero])
    oid = np.full(NB, -1, dtype=np.int64)
    oid[~zero] = np.searchsorted(reps, rep[~zero])
    sign[zero] = 0
    return oid, sign, len(reps)


def extract(P):
    q = [np.zeros_like(P) for _ in range(4)]
    for r in range(5):
        for c in range(5):
            bit = (P >> (5 * r + c)) & 1
            if c <= 3: q[0] |= bit << blk(r, c)
            if c >= 1: q[1] |= bit << blk(r, c - 1)
            if r <= 3: q[2] |= bit << blk(c, r)
            if r >= 1: q[3] |= bit << blk(c, r - 1)
    return q


def cval(P, w):
    dirs = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]
    v = np.zeros_like(P)
    for dr, dc in dirs:
        ok = np.ones(len(P), dtype=bool)
        for i in range(5):
            r, c = 2 + (i - 2) * dr, 2 + (i - 2) * dc
            bit = (P >> (5 * r + c)) & 1
            ok &= bit == (1 if w[i] == 'A' else 0)
        v += ok
    return v


def run(w, K=20000, maxit=200, seeds=()):
    os.makedirs(TMP, exist_ok=True)
    t0 = time.time()
    oid, sign, nvar = orbits()
    print(w, 'orbit variables', nvar, flush=True)
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('threads', 1)
    inf = highspy.kHighsInf
    h.addVars(nvar + 1, np.r_[np.full(nvar, -20.0), -inf], np.r_[np.full(nvar, 20.0), inf])
    cost = np.zeros(nvar + 1); cost[nvar] = 1
    h.changeColsCost(nvar + 1, np.arange(nvar + 1, dtype=np.int32), cost)
    seen = set()

    def add(P):
        q = extract(P)
        cv = cval(P, w)
        lows, starts, idxs, vals = [], [], [], []
        for k in range(len(P)):
            d = {}
            for qq, sg in zip(q, (1, -1, 1, -1)):
                s = int(qq[k])
                if oid[s] >= 0:
                    d[int(oid[s])] = d.get(int(oid[s]), 0) - sg * int(sign[s])
            d = {a: b for a, b in d.items() if b}
            key = (int(cv[k]), tuple(sorted(d.items())))
            if key in seen:
                continue
            seen.add(key)
            starts.append(len(idxs))
            for a, b in d.items():
                idxs.append(a); vals.append(float(b))
            idxs.append(nvar); vals.append(1.0)
            lows.append(float(cv[k]))
        if lows:
            h.addRows(len(lows), np.array(lows), np.full(len(lows), inf), len(idxs),
                      np.array(starts, dtype=np.int32), np.array(idxs, dtype=np.int32), np.array(vals))
        return len(lows)

    rng = np.random.default_rng(0)
    init = list(rng.integers(0, 1 << 25, 3000)) + list(seeds)
    print('initial rows', add(np.array(init, dtype=np.int64)), flush=True)
    for it in range(1, maxit + 1):
        h.run()
        x = np.array(h.getSolution().col_value)
        t = x[nvar]
        F = np.zeros(NB); m = oid >= 0
        F[m] = sign[m] * x[oid[m]]
        F.tofile(f'{TMP}/F2_{w}.bin')
        out = subprocess.run([os.path.join(D, 'sep2'), w, f'{TMP}/F2_{w}.bin', repr(t), '1e-7', str(K), f'{TMP}/v2_{w}.bin'],
                             capture_output=True, text=True).stdout.strip()
        mx = float(out.split()[1])
        print(f'{w} iter {it} rows {h.getNumRow()} t={t:.8f} true-bound<={mx:.8f} | {out} ({time.time() - t0:.0f}s)', flush=True)
        V = np.fromfile(f'{TMP}/v2_{w}.bin', dtype=np.uint32).astype(np.int64)
        if len(V) == 0 or add(V) == 0:
            break
    F.tofile(os.path.join(D, f'F_{w}_5x5.bin'))
    print(w, 'FINAL LP bound', t, 'valid bound (max over all patterns)', mx)
    return t, mx


if __name__ == '__main__':
    run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 20000)
