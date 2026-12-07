#!/usr/bin/env python3
"""Stabilised (in-out) cutting-plane solver for the symmetry-reduced dual stationary LPs.

usage:  cpstab.py 3d                 (ABB in 3 dimensions, 3x3x3 windows; see sep3.c / abb3d.py)
        cpstab.py 2d WORD            (binary 5-letter word in 2 dimensions, 5x5 windows; see sep2.c / cp2d.py)

At each round: LP over current rows gives (F_lp, t_lp) (a lower bound on the LP value);
query point F_q = a*F_lp + (1-a)*F_c, separated exactly over all patterns by the C oracle, whose
max gives a VALID upper bound for C_d(w) for that F_q; the best such F is kept as centre F_c.
Seeds: windows of many periodic 'linear' grids x -> f(a.x mod m).
"""
import sys, os, subprocess, time, itertools
import numpy as np
import highspy

D = os.path.dirname(os.path.abspath(__file__))
TMP = '/tmp/stackab_racer'
os.makedirs(TMP, exist_ok=True)
mode = sys.argv[1]


def make_maps(oid, sign, nvar, cellbits, shapes, images):
    """shapes: list of cell-lists; images(cells) -> list of distinct symmetric images.
    Returns list of (oid_k, sign_k) maps sharing one remapped variable index space."""
    if not shapes:
        return [(oid, sign)], nvar
    raw = []
    NSl = len(oid)
    for cells in shapes:
        for img in images(cells):
            keep = 0
            for cell in img:
                for bit in cellbits(cell):
                    keep |= 1 << bit
            emb = np.arange(NSl, dtype=np.int64) & keep
            raw.append((oid[emb], sign[emb]))
    used = np.unique(np.concatenate([o[o >= 0] for o, _ in raw]))
    remap = np.full(nvar, -1, dtype=np.int64); remap[used] = np.arange(len(used))
    maps = [(np.where(o >= 0, remap[np.maximum(o, 0)], -1), np.where(o >= 0, sg, 0)) for o, sg in raw]
    print('potential maps', len(maps), 'variables', len(used), flush=True)
    return maps, len(used)


SUBS = os.environ.get('SUBS')  # sub-shapes separated by ';', cells separated by ','
if mode == '3d':
    import abb3d as M
    oid0, sign0, nvar0 = M.slab_orbits()

    def images3(cells):
        out = set()
        for sw in (0, 1):
            for fa in (0, 1):
                for fb in (0, 1):
                    img = []
                    for c in cells:
                        a, b = int(c[0]), int(c[1])
                        if sw: a, b = b, a
                        if fa: a = 2 - a
                        if fb: b = 2 - b
                        img.append((a, b))
                    out.add(tuple(sorted(img)))
        return sorted(out)
    shapes = [s.split(',') for s in SUBS.split(';')] if SUBS else []
    maps, nvar = make_maps(oid0, sign0, nvar0, lambda ab: [9 * s_ + 3 * ab[0] + ab[1] for s_ in range(2)], shapes, images3)
    NS = 1 << 18
    dim, win = 3, 3
    word = 'ABB'

    def rows_raw(P):
        Cs, Vs = [], []
        for o, sg in maps:
            C, V = M.rows_for(P, o, sg, nvar)
            Cs.append(C); Vs.append(V)
        return np.concatenate(Cs, 1), np.concatenate(Vs, 1), M.cval(P)

    def sep(Ffile, t, K, out):
        return subprocess.run([os.path.join(D, 'sep3'), Ffile, repr(t), '1e-9', str(K), out], capture_output=True, text=True).stdout
    tag = 'ABB3d' + ('_' + SUBS.replace(',', '').replace(';', 'x') if SUBS else '')
else:
    import cp2d as M
    word = sys.argv[2]
    oid0, sign0, nvar0 = M.orbits()

    def images2(cells):  # cells are rows r of the 5x4 block; symmetry r -> 4-r
        out = {tuple(sorted(int(r) for r in cells)), tuple(sorted(4 - int(r) for r in cells))}
        return sorted(out)
    shapes = [s.split(',') for s in SUBS.split(';')] if SUBS else []
    maps, nvar = make_maps(oid0, sign0, nvar0, lambda r: [4 * r + c for c in range(4)], shapes, images2)
    NS = 1 << 20
    dim, win = 2, 5

    def rows_raw(P):
        q = M.extract(P)
        Cs, Vs = [], []
        for o, sg in maps:
            Cs.append(np.stack([o[x] for x in q], 1))
            Vs.append(np.stack([s_ * sg[x] for x, s_ in zip(q, (1, -1, 1, -1))], 1))
        return np.concatenate(Cs, 1), np.concatenate(Vs, 1), M.cval(P, word)

    def sep(Ffile, t, K, out):
        return subprocess.run([os.path.join(D, 'sep2'), word, Ffile, repr(t), '1e-9', str(K), out], capture_output=True, text=True).stdout
    tag = word + ('_' + SUBS.replace(',', '').replace(';', 'x') if SUBS else '')


def Fof(x):
    F = np.zeros(NS)
    for o, sg in maps:
        m = o >= 0
        F[m] += sg[m] * x[o[m]]
    return F


def window_bits(grid, dim, win):
    """all window patterns (with the bit conventions of the oracles) of a periodic grid (numpy array of 0/1)."""
    pats = set()
    sh = grid.shape
    for q in itertools.product(*[range(s) for s in sh]):
        P = 0
        for off in itertools.product(range(win), repeat=dim):
            cell = tuple((q[i] + off[i]) % sh[i] for i in range(dim))
            if grid[cell]:
                b = 0
                for i in range(dim):
                    b = b * win + off[i]
                P |= 1 << b
        pats.add(P)
    return pats


def count(grid, w):
    dim = grid.ndim
    tot = 0
    for v in itertools.product((-1, 0, 1), repeat=dim):
        if not any(v):
            continue
        ok = np.ones(grid.shape, dtype=bool)
        for i, ch in enumerate(w):
            sh = np.roll(grid, shift=[-i * x for x in v], axis=tuple(range(dim)))
            ok &= sh == (1 if ch == 'A' else 0)
        tot += ok.sum()
    return tot / grid.size


def seeds():
    pats = set()
    best = 0
    ms = range(2, 8) if dim == 3 else range(2, 11)
    for m in ms:
        idx = np.indices((m,) * dim)
        for a in itertools.product(range(m), repeat=dim):
            if not any(a):
                continue
            lin = sum(a[i] * idx[i] for i in range(dim)) % m
            for R in range(1, (1 << m) - 1):
                f = np.array([(R >> r) & 1 for r in range(m)])
                g = f[lin]
                cc = count(g, word)
                best = max(best, cc)
                if cc >= best - 0.35:
                    pats |= window_bits(g, dim, win)
    return pats, best


def main():
    t0 = time.time()
    cf = f'{TMP}/seeds_{tag.split("_")[0]}.npy'
    if os.path.exists(cf):
        S, best = set(int(v) for v in np.load(cf)), -1
    else:
        S, best = seeds()
        np.save(cf, np.array(sorted(S), dtype=np.int64))
    print(tag, 'seed patterns', len(S), 'best linear-grid concentration', best, f'({time.time() - t0:.0f}s)', flush=True)
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('threads', 1)
    inf = highspy.kHighsInf
    B = 30.0
    h.addVars(nvar + 1, np.r_[np.full(nvar, -B), -inf], np.r_[np.full(nvar, B), inf])
    cost = np.zeros(nvar + 1); cost[nvar] = 1
    h.changeColsCost(nvar + 1, np.arange(nvar + 1, dtype=np.int32), cost)
    seen = set()

    ALLP = []

    def add(P):
        ALLP.append(np.asarray(P, dtype=np.int64))
        C, V, cv = rows_raw(P)
        lows, starts, idxs, vals = [], [], [], []
        for k in range(len(P)):
            d = {}
            for c, v in zip(C[k], V[k]):
                if v and c >= 0:
                    d[int(c)] = d.get(int(c), 0) - int(v)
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

    if os.environ.get('SEEDFILE'):
        S |= set(int(v) for v in np.load(os.environ['SEEDFILE']))
    print('seed rows', add(np.array(sorted(S), dtype=np.int64)), flush=True)
    Fc = np.zeros(NS)
    Fc.tofile(f'{TMP}/Fq_{tag}.bin')
    ubc = float(sep(f'{TMP}/Fq_{tag}.bin', 0.0, 10, f'{TMP}/vq_{tag}.bin').split()[1])
    print('centre F=0 bound', ubc, flush=True)
    alpha = float(os.environ.get('ALPHA', '0.3'))
    K = int(os.environ.get('K', '30000'))
    for it in range(1, 400):
        h.run()
        x = np.array(h.getSolution().col_value)
        tlp = x[nvar]
        Flp = Fof(x)
        a = alpha
        Fq = a * Flp + (1 - a) * Fc
        Fq.tofile(f'{TMP}/Fq_{tag}.bin')
        out = sep(f'{TMP}/Fq_{tag}.bin', tlp, K, f'{TMP}/vq_{tag}.bin')
        mx = float(out.split()[1])
        if mx < ubc - 1e-12:
            ubc = mx; Fc = Fq; Fc.tofile(os.path.join(D, f'Fbest_{tag}.bin'))
        V = np.fromfile(f'{TMP}/vq_{tag}.bin', dtype=np.uint32).astype(np.int64)
        na = add(V) if len(V) else 0
        if na == 0 and a < 1:
            # nothing new at query: also separate at the LP point itself
            Flp.tofile(f'{TMP}/Fq_{tag}.bin')
            out2 = sep(f'{TMP}/Fq_{tag}.bin', tlp, K, f'{TMP}/vq_{tag}.bin')
            mx2 = float(out2.split()[1])
            if mx2 < ubc - 1e-12:
                ubc = mx2; Fc = Flp.copy(); Fc.tofile(os.path.join(D, f'Fbest_{tag}.bin'))
            V = np.fromfile(f'{TMP}/vq_{tag}.bin', dtype=np.uint32).astype(np.int64)
            na = add(V) if len(V) else 0
        np.save(f'{TMP}/pats_{tag}.npy', np.unique(np.concatenate(ALLP)))
        print(f'{tag} it {it} rows {h.getNumRow()} LP-lower {tlp:.7f} valid-upper {ubc:.7f} (query max {mx:.5f}) added {na} ({time.time() - t0:.0f}s)', flush=True)
        if ubc - tlp < 1e-7 or na == 0:
            break
    print(tag, 'DONE: LP value in [', tlp, ',', ubc, ']')
    np.save(os.path.join(D, f'xlp_{tag}.npy'), x)


if __name__ == '__main__':
    main()
