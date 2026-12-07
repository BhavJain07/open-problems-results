#!/usr/bin/env python3
"""Cutting-plane solution of the symmetry-reduced dual of the 3x3x3 stationary LP for C_3(ABB).

Dual: minimise t subject to, for all 27-bit patterns P,
      c(P) + sum_{i=x,y,z} ( F(lo_i P) - F(hi_i P) ) <= t,
where F is a function on 3x3x2 slabs (see sep3.c for conventions), taken invariant under
the transverse D4 and anti-invariant under the thickness flip rho (this is the
symmetrisation of an arbitrary dual solution over the 48-element cube group).
Writes F_abb3d.bin (float64, 2^18) and abb3d_state.npz.
"""
import sys, os, subprocess, time
import numpy as np
import highspy

D = os.path.dirname(os.path.abspath(__file__))
TMP = '/tmp/stackab_racer'
NS = 1 << 18


def slab_bit(s, a, b):
    return 9 * s + 3 * a + b


# --- H = D4(transverse) x <rho>, with character chi(rho) = -1
def transforms():
    out = []
    d4 = []
    for sw in (0, 1):
        for fa in (0, 1):
            for fb in (0, 1):
                d4.append((sw, fa, fb))
    for r in (0, 1):
        for g in d4:
            out.append((r, g))
    return out


def apply(sl, tr):
    r, (sw, fa, fb) = tr
    out = np.zeros_like(sl)
    for s in range(2):
        for a in range(3):
            for b in range(3):
                bit = (sl >> slab_bit(s, a, b)) & 1
                a2, b2 = (b, a) if sw else (a, b)
                a2 = 2 - a2 if fa else a2
                b2 = 2 - b2 if fb else b2
                s2 = 1 - s if r else s
                out |= bit << slab_bit(s2, a2, b2)
    return out


def slab_orbits():
    S = np.arange(NS, dtype=np.int64)
    trs = transforms()
    imgs = [(apply(S, tr), -1 if tr[0] else 1) for tr in trs]
    rep = np.full(NS, NS, dtype=np.int64)
    for im, _ in imgs:
        rep = np.minimum(rep, im)
    # sign of s relative to its rep: find h with h(s) = rep; chi(h)
    sign = np.zeros(NS, dtype=np.int64)
    zero = np.zeros(NS, dtype=bool)
    for im, ch in imgs:
        hit = im == rep
        # if two transforms with different chi map s to rep, s is forced 0
        conflict = hit & (sign != 0) & (sign != ch)
        zero |= conflict
        sign = np.where(hit & (sign == 0), ch, sign)
    # forced-zero propagates to whole orbit
    zrep = np.unique(rep[zero])
    zero |= np.isin(rep, zrep)
    reps = np.unique(rep[~zero])
    oid = np.full(NS, -1, dtype=np.int64)
    oid[~zero] = np.searchsorted(reps, rep[~zero])
    sign[zero] = 0
    return oid, sign, len(reps)


# --- slab extraction for numpy arrays of patterns
def extract(P, ax, hl):
    out = np.zeros_like(P)
    for x in range(3):
        for y in range(3):
            for z in range(3):
                c = (x, y, z)
                s = c[ax] - hl
                if s < 0 or s > 1:
                    continue
                o = [c[j] for j in range(3) if j != ax]
                out |= ((P >> (9 * x + 3 * y + z)) & 1) << slab_bit(s, o[0], o[1])
    return out


def cval(P):
    v = np.zeros_like(P)
    for j in range(13):
        v += ((P >> j) ^ (P >> (26 - j))) & 1
    return v * (1 - ((P >> 13) & 1))


def rows_for(P, oid, sign, nvar):
    """Return dict-of-coeffs rows as (indices, values) arrays per pattern (dense small)."""
    cols = []
    vals = []
    for ax in range(3):
        for hl, sg in ((0, 1), (1, -1)):
            s = extract(P, ax, hl)
            cols.append(oid[s])
            vals.append(sg * sign[s])
    C = np.stack(cols, 1)
    V = np.stack(vals, 1)
    return C, V


def main():
    os.makedirs(TMP, exist_ok=True)
    t0 = time.time()
    oid, sign, nvar = slab_orbits()
    print('slab orbit variables:', nvar, 'time', round(time.time() - t0, 1), flush=True)
    # initial patterns: windows of (Z/3)^3 grids with A-set = {x : a.x = 0 mod 3}, plus random
    pats = set()
    for a in np.ndindex(3, 3, 3):
        if a == (0, 0, 0):
            continue
        for off in range(3):
            P = 0
            for x in range(3):
                for y in range(3):
                    for z in range(3):
                        if (a[0] * x + a[1] * y + a[2] * z + off) % 3 == 0:
                            P |= 1 << (9 * x + 3 * y + z)
            pats.add(P)
    rng = np.random.default_rng(1)
    pats |= set(int(p) for p in rng.integers(0, 1 << 27, 2000))
    P = np.array(sorted(pats), dtype=np.int64)

    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('threads', 1)
    inf = highspy.kHighsInf
    # vars: f_0..f_{nvar-1}, t
    h.addVars(nvar + 1, np.r_[np.full(nvar, -50.0), -inf], np.r_[np.full(nvar, 50.0), inf])
    cost = np.zeros(nvar + 1); cost[nvar] = 1
    h.changeColsCost(nvar + 1, np.arange(nvar + 1, dtype=np.int32), cost)
    seen = set()

    def add(P):
        C, V = rows_for(P, oid, sign, nvar)
        cv = cval(P)
        n_added = 0
        lows, starts, idxs, vals = [], [], [], []
        for k in range(len(P)):
            d = {}
            for c, v in zip(C[k], V[k]):
                if v != 0 and c >= 0:
                    d[int(c)] = d.get(int(c), 0) - int(v)   # t - sum(...) >= c
            d = {c: v for c, v in d.items() if v != 0}
            key = (int(cv[k]), tuple(sorted(d.items())))
            if key in seen:
                continue
            seen.add(key)
            starts.append(len(idxs))
            for c, v in d.items():
                idxs.append(c); vals.append(float(v))
            idxs.append(nvar); vals.append(1.0)
            lows.append(float(cv[k]))
            n_added += 1
        if n_added:
            h.addRows(n_added, np.array(lows), np.full(n_added, inf), len(idxs),
                      np.array(starts, dtype=np.int32), np.array(idxs, dtype=np.int32), np.array(vals))
        return n_added

    print('initial rows', add(P), flush=True)
    it = 0
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    while True:
        it += 1
        h.run()
        x = np.array(h.getSolution().col_value)
        t = x[nvar]
        F = np.zeros(NS)
        m = oid >= 0
        F[m] = sign[m] * x[oid[m]]
        F.tofile(f'{TMP}/F_cur.bin')
        out = subprocess.run([os.path.join(D, 'sep3'), f'{TMP}/F_cur.bin', repr(t), '1e-7', str(K), f'{TMP}/viol.bin'],
                             capture_output=True, text=True).stdout.strip()
        print(f'iter {it} rows {h.getNumRow()} t={t:.9f}  sep: {out}  ({time.time() - t0:.0f}s)', flush=True)
        V = np.fromfile(f'{TMP}/viol.bin', dtype=np.uint32).astype(np.int64)
        if len(V) == 0:
            break
        na = add(V)
        if na == 0:
            print('no new rows (numerical?)'); break
    np.savez(os.path.join(D, 'abb3d_state.npz'), x=x, t=t, oid=oid, sign=sign)
    F.tofile(os.path.join(D, 'F_abb3d.bin'))
    print('final t =', t)


if __name__ == '__main__':
    main()
