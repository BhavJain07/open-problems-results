"""CNF encoding: can N boxes l x w be packed in L x W?

Variables: one per box placement with lower-left corner on raster points (both orientations);
one waste variable u_c per unit cell c.  Each cell is covered exactly once by a placed box or
its waste variable (sequential AMO + ALO), and sum u_c <= B = L*W - N*l*w (sequential counter).
Raster-point normalisation (Scheithauer-Terno) makes the placement restriction lossless.
usage: cnf.py L W l w N out.cnf
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plp import positions


def main():
    L, W, l, w, N = map(int, sys.argv[1:6])
    out = sys.argv[6]
    B = L * W - N * l * w
    RL, RW, boxes = positions(L, W, l, w)
    nv = 0
    def new():
        nonlocal nv
        nv += 1
        return nv
    bv = [new() for _ in boxes]
    cover = [[[] for _ in range(W)] for _ in range(L)]
    for k, (x, y, dx, dy) in enumerate(boxes):
        for i in range(x, x + dx):
            for j in range(y, y + dy):
                cover[i][j].append(bv[k])
    cls = []
    u = {}
    for i in range(L):
        for j in range(W):
            uc = new(); u[(i, j)] = uc
            lits = cover[i][j] + [uc]
            cls.append(lits[:])  # at least one
            # sequential AMO
            if len(lits) <= 5:
                for a in range(len(lits)):
                    for b in range(a + 1, len(lits)):
                        cls.append([-lits[a], -lits[b]])
            else:
                s = [new() for _ in range(len(lits) - 1)]
                cls.append([-lits[0], s[0]])
                for t in range(1, len(lits) - 1):
                    cls.append([-lits[t], s[t]])
                    cls.append([-s[t - 1], s[t]])
                    cls.append([-lits[t], -s[t - 1]])
                cls.append([-lits[-1], -s[-1]])
    # sum u <= B, sequential counter (Sinz)
    xs = list(u.values())
    n = len(xs)
    if B == 0:
        for x in xs:
            cls.append([-x])
    else:
        R = [[new() for _ in range(B)] for _ in range(n)]
        cls.append([-xs[0], R[0][0]])
        for j in range(1, B):
            cls.append([-R[0][j]])
        for i in range(1, n):
            cls.append([-xs[i], R[i][0]])
            cls.append([-R[i - 1][0], R[i][0]])
            for j in range(1, B):
                cls.append([-xs[i], -R[i - 1][j - 1], R[i][j]])
                cls.append([-R[i - 1][j], R[i][j]])
            cls.append([-xs[i], -R[i - 1][B - 1]])
    with open(out, "w") as f:
        f.write(f"p cnf {nv} {len(cls)}\n")
        for c in cls:
            f.write(" ".join(map(str, c)) + " 0\n")
    print(out, nv, len(cls), "boxes", len(boxes), "B", B)


if __name__ == "__main__":
    main()
