"""Brute force over all primitive periodic patterns (Lyndon words) up to length NMAX
at several edges; float screening, then exact (Fraction) re-check of the leaders."""
import sys
from fractions import Fraction as Fr

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 18


def lyndon(n, k=2):
    w = [-1]
    while w:
        w[-1] += 1
        m = len(w)
        if n % m == 0 or True:
            yield tuple(w)
        while len(w) < n:
            w.append(w[len(w) - m])
        while w and w[-1] == k - 1:
            w.pop()


def mats(e, num=float):
    a = num(1) / 2 - e
    p1 = num(1) / 10 - e
    p2 = num(3) / 4 - e
    out = []
    for w in ([a, a, a], [p1, p2, p2]):
        P = [[0, 0, 0] for _ in range(3)]
        for i in range(3):
            P[i][(i + 1) % 3] += w[i]
            P[i][(i - 1) % 3] += 1 - w[i]
        out.append((P, [2 * x - 1 for x in w]))
    return out


def mm(X, Y):
    return [[sum(X[i][k] * Y[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def drift(word, G):
    Pc = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    for s in word:
        Pc = mm(Pc, G[s][0])
    # stationary: solve via cofactors of (I - Pc) (Markov chain tree / adjugate)
    A = [[(1 if i == j else 0) - Pc[i][j] for j in range(3)] for i in range(3)]
    # pi_j proportional to principal minor of A deleting row/col j
    def minor(j):
        idx = [k for k in range(3) if k != j]
        return A[idx[0]][idx[0]] * A[idx[1]][idx[1]] - A[idx[0]][idx[1]] * A[idx[1]][idx[0]]
    pi = [minor(j) for j in range(3)]
    Z = sum(pi)
    pi = [x / Z for x in pi]
    tot = 0
    for s in word:
        P, rr = G[s]
        tot += sum(pi[i] * rr[i] for i in range(3))
        pi = [sum(pi[i] * P[i][j] for i in range(3)) for j in range(3)]
    return tot / len(word)


def name(w):
    return "".join("AB"[x] for x in w)


if __name__ == "__main__":
    words = [w for w in lyndon(NMAX)]
    print(f"{len(words)} Lyndon words of length <= {NMAX}")
    EPS = ["0", "1/200", "1/50", "1/25", "3/50", "2/25", "9/100", "93/1000", "9360671814/100000000000",
           "9360671815/100000000000", "47/500", "97/1000", "1/10"]
    for es in EPS:
        ef = float(Fr(es))
        G = mats(ef)
        res = sorted(((drift(w, G), name(w)) for w in words), reverse=True)
        top = res[:4]
        # exact recheck of the leaders
        Ge = mats(Fr(es), Fr)
        ex = sorted(((drift(tuple("AB".index(c) for c in nm), Ge), nm) for _, nm in res[:8]), reverse=True)
        gap = float(ex[0][0] - ex[1][0])
        print(f"eps={es:>24}: best {ex[0][1]:>8} g={float(ex[0][0]):+.12f}  2nd {ex[1][1]:>10} "
              f"(exact gap {gap:.3e}); float top4 {[t[1] for t in top]}")
