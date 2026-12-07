#!/usr/bin/env python3
"""Stage 2, second decider: SAT with LRAT proofs checked by cake_lpr.

For each candidate set S (lines "k AxBxC AxBxC ..." as written by antixc -s or
enum2.py), build a CNF that is satisfiable whenever the container has a tiling
using exactly the types of S:

  variables  x_p for every placement p (type, orientation, position) of a type
             of S inside the container, plus auxiliary sequential-counter vars;
  (T) for every type t of S:   OR of x_p over the placements p of t;
  (C) for every cell c:        OR of x_p over the placements covering c;
  (A) for every cell c:        at most one x_p covering c (Sinz sequential
                               counter; aux vars s_1..s_{m-1} per cell).

Soundness of an UNSAT answer: given a tiling with the types of S, set x_p true
for its pieces, false otherwise, and set the counter variables of each cell to
the standard values (s_i true iff one of the first i covering placements is
true).  This satisfies (T), (C) and (A).  So UNSAT implies no tiling with the
set S.  If the solver says SAT, the model is decoded and checked from scratch.

Each UNSAT answer is certified: cadical writes a binary LRAT proof, and
cake_lpr (verified checker, CakeML) must print "s VERIFIED UNSAT".

Proofs are never stored: cadical streams binary LRAT into a FIFO that cake_lpr
reads concurrently (a single 8-cube instance produced a 1 GB proof).

Option --sym (reflection symmetry breaking, used for the 9-cube runs): let t0
be the type of S of largest volume (ties: lexicographically largest).  Only
placements of t0 with 2x+dx <= W, 2y+dy <= H, 2z+dz <= D are generated.
Sound: if a tiling with set S exists, reflect it in every axis i where t0's
piece violates the inequality (x -> W-x-dx turns 2x+dx > W into
2x'+dx < W); reflections map tilings to tilings with the same piece types.

Option --tl=SECONDS: time limit per instance for cadical (result UNKNOWN).

Usage: sat2.py W H D setsfile [first_index] [last_index] [--sym] [--tl=S]
"""
import itertools
import os
import subprocess
import sys
import time

TOOLS = "results/five-sages/tools"
CADICAL = os.path.join(TOOLS, "cadical")
CAKE = os.path.join(TOOLS, "cake_lpr")
WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work")


def build(W, H, D, types, sym=False):
    nv = 0
    places = []  # (type index, x, y, z, dx, dy, dz)
    ncell = W * H * D
    cover = [[] for _ in range(ncell)]  # cell index x + W*(y + H*z) -> list of vars
    tvars = []
    t0 = max(range(len(types)), key=lambda i: (types[i][0] * types[i][1] * types[i][2], types[i]))
    for ti, t in enumerate(types):
        vs = []
        for d in sorted(set(itertools.permutations(t))):
            dx, dy, dz = d
            if dx > W or dy > H or dz > D:
                continue
            offs = [a + W * (b + H * c) for c in range(dz) for b in range(dy) for a in range(dx)]
            for z in range(D - dz + 1):
                for y in range(H - dy + 1):
                    for x in range(W - dx + 1):
                        if sym and ti == t0 and (2 * x + dx > W or 2 * y + dy > H or 2 * z + dz > D):
                            continue
                        nv += 1
                        places.append((ti, x, y, z, dx, dy, dz))
                        vs.append(nv)
                        base = x + W * (y + H * z)
                        for o in offs:
                            cover[base + o].append(nv)
        tvars.append(vs)
    clauses = []
    for vs in tvars:
        clauses.append(vs)
    for vs in cover:
        clauses.append(vs)  # empty clause if no placement covers the cell (then trivially UNSAT)
        m = len(vs)
        if m <= 1:
            continue
        if m <= 4:
            for a, b in itertools.combinations(vs, 2):
                clauses.append((-a, -b))
            continue
        # Sinz sequential counter, at most one; s[i] = nv+1+i
        s0 = nv + 1
        nv += m - 1
        clauses.append((-vs[0], s0))
        for i in range(1, m - 1):
            si = s0 + i
            clauses.append((-vs[i], si))
            clauses.append((-(si - 1), si))
            clauses.append((-vs[i], -(si - 1)))
        clauses.append((-vs[m - 1], -(s0 + m - 2)))
    return nv, clauses, places


def check_tiling(W, H, D, types, pieces):
    def fits(p, q):
        return any(all(a <= b for a, b in zip(pp, q)) for pp in itertools.permutations(p))
    seen = set()
    for (x, y, z, dx, dy, dz) in pieces:
        assert 0 <= x and x + dx <= W and 0 <= y and y + dy <= H and 0 <= z and z + dz <= D
        for c in itertools.product(range(x, x + dx), range(y, y + dy), range(z, z + dz)):
            assert c not in seen
            seen.add(c)
    assert len(seen) == W * H * D and len(pieces) >= 2
    sz = [p[3:] for p in pieces]
    for a, b in itertools.combinations(sz, 2):
        assert not fits(a, b) and not fits(b, a)
    return True


def main():
    opts = [a for a in sys.argv[1:] if a.startswith("--")]
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sym = "--sym" in opts
    tl = 0
    for o in opts:
        if o.startswith("--tl="):
            tl = int(o[5:])
    W, H, D = (int(a) for a in args[0:3])
    lines = [l.split() for l in open(args[3]) if l.strip() and not l.startswith("#")]
    lo = int(args[4]) if len(args) > 4 else 0
    hi = int(args[5]) if len(args) > 5 else len(lines) - 1
    nunk = 0
    os.makedirs(WORK, exist_ok=True)
    tag = "%dx%dx%d_%d" % (W, H, D, os.getpid())
    cnf = os.path.join(WORK, tag + ".cnf")
    prf = os.path.join(WORK, tag + ".fifo")
    nunsat = nsat = nfail = 0
    t0 = time.time()
    for idx in range(lo, hi + 1):
        p = lines[idx]
        types = [tuple(int(v) for v in t.split("x")) for t in p[1:]]
        assert int(p[0]) == len(types)
        nv, clauses, places = build(W, H, D, types, sym)
        with open(cnf, "w") as f:
            f.write("p cnf %d %d\n" % (nv, len(clauses)))
            f.write("".join(" ".join(map(str, c)) + " 0\n" for c in clauses))
        t1 = time.time()
        if os.path.exists(prf):
            os.remove(prf)
        os.mkfifo(prf)
        cake = subprocess.Popen([CAKE, cnf, prf], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        cmd = [CADICAL, "-q", "--lrat", "--binary=true"]
        if tl:
            cmd += ["-t", str(tl)]
        r = subprocess.run(cmd + [cnf, prf], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        t2 = time.time()
        kout, _ = cake.communicate()
        t3 = time.time()
        status = "?"
        if r.returncode == 20:
            if "s VERIFIED UNSAT" in kout:
                status = "UNSAT_VERIFIED"
                nunsat += 1
            else:
                status = "UNSAT_CHECK_FAILED " + kout.strip().replace("\n", " | ")[:200]
                nfail += 1
        elif r.returncode == 10:
            model = set()
            for line in r.stdout.splitlines():
                if line.startswith("v "):
                    model.update(int(v) for v in line[2:].split() if int(v) > 0)
            pieces = [pl[1:] for i, pl in enumerate(places) if (i + 1) in model]
            check_tiling(W, H, D, types, pieces)
            status = "SAT_TILING_CHECKED " + " ".join("[%d,%d,%d;%d,%d,%d]" % pc for pc in pieces)
            nsat += 1
        elif r.returncode == 0:
            status = "UNKNOWN_TIMEOUT"
            nunk += 1
        else:
            status = "ERROR rc=%d" % r.returncode
            nfail += 1
        print("SET %d %s vars=%d clauses=%d solve=%.2fs checklag=%.2fs sym=%d -> %s"
              % (idx, " ".join(p[1:]), nv, len(clauses), t2 - t1, t3 - t2, int(sym), status), flush=True)
        for fn in (cnf, prf):
            if os.path.exists(fn):
                os.remove(fn)
    print("SATSUMMARY W=%d H=%d D=%d sets=%d..%d sym=%d unsat_verified=%d sat=%d unknown=%d failed=%d time=%.1fs"
          % (W, H, D, lo, hi, int(sym), nunsat, nsat, nunk, nfail, time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
