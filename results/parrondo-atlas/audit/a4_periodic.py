"""Independent audit: exhaustive exact enumeration of primitive periodic patterns.

Own Lyndon-word generator (Duval), own Fraction 3x3 stationary solver
(Gaussian elimination, not cofactors), exact drift per pattern.
Then float extension to longer lengths to see whether ABABB stays on top,
and a check of the M=2 parity-locking loophole for periodic play.
"""
import sys
from fractions import Fraction as Fr
import numpy as np


def lyndon(n, alpha='AB'):
    k = len(alpha); w = [-1]
    while w:
        w[-1] += 1
        m = len(w)
        if m <= n:
            yield ''.join(alpha[i] for i in w)
        while len(w) < n:
            w.append(w[len(w) - m])
        while w and w[-1] == k - 1:
            w.pop()


def mats(eps, M=3, one=Fr(1)):
    a = one / 2 - eps
    wB = [one / 10 - eps] + [3 * one / 4 - eps] * (M - 1)
    ws = {'A': [a] * M, 'B': wB}
    Ps = {}
    for k, w in ws.items():
        P = [[one * 0] * M for _ in range(M)]
        for i in range(M):
            P[i][(i + 1) % M] += w[i]; P[i][(i - 1) % M] += 1 - w[i]
        Ps[k] = P
    return ws, Ps


def mm(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def stat_gauss(Q):
    n = len(Q)
    A = [[Q[j][i] - (1 if i == j else 0) for j in range(n)] for i in range(n)]
    A[-1] = [Fr(1)] * n
    b = [Fr(0)] * (n - 1) + [Fr(1)]
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]; b[c], b[p] = b[p], b[c]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c] / A[c][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]; b[r] -= f * b[c]
    return [b[i] / A[i][i] for i in range(n)]


def drift(word, ws, Ps):
    M = len(ws['A'])
    Q = [[Fr(int(i == j)) for j in range(M)] for i in range(M)]
    for s in word:
        Q = mm(Q, Ps[s])
    pi = stat_gauss(Q)
    tot = Fr(0)
    for s in word:
        tot += sum(pi[i] * (2 * ws[s][i] - 1) for i in range(M))
        pi = [sum(pi[k] * Ps[s][k][j] for k in range(M)) for j in range(M)]
    return tot / len(word)


if __name__ == '__main__':
    words = list(lyndon(12))
    print("number of Lyndon words of length <= 12:", len(words))
    for eps in [Fr(1, 200), Fr(0)]:
        ws, Ps = mats(eps)
        res = sorted(((drift(w, ws, Ps), w) for w in words), reverse=True)
        print(f"eps={eps}: top5", [(w, float(d)) for d, w in res[:5]], " ABABB exact:", res[0][0] if res[0][1] == 'ABABB' else None,
              " #win:", sum(1 for d, _ in res if d > 0), " #zero:", sum(1 for d, _ in res if d == 0), " margin best-second:", float(res[0][0] - res[1][0]))
    # float extension
    L = int(sys.argv[1]) if len(sys.argv) > 1 else 18
    for eps in [0.005, 0.0]:
        a = 0.5 - eps; wB = np.array([0.1 - eps, 0.75 - eps, 0.75 - eps]); wA = np.full(3, a)
        def P(w):
            m = np.zeros((3, 3))
            for i in range(3):
                m[i, (i + 1) % 3] += w[i]; m[i, (i - 1) % 3] += 1 - w[i]
            return m
        PP = {'A': P(wA), 'B': P(wB)}; WW = {'A': wA, 'B': wB}
        best = []; n = 0
        for w in lyndon(L):
            n += 1
            Q = np.eye(3)
            for s in w: Q = Q @ PP[s]
            vals, vecs = np.linalg.eig(Q.T); v = np.real(vecs[:, np.argmin(abs(vals - 1))]); v /= v.sum()
            tot = 0.0
            for s in w:
                tot += v @ (2 * WW[s] - 1); v = v @ PP[s]
            best.append((tot / len(w), w))
        best.sort(reverse=True)
        print(f"float eps={eps}: {n} Lyndon words of length <= {L}; top3 {[(w, round(d, 8)) for d, w in best[:3]]}")
    # M=2 periodic loophole: a=0.49, p1=0.05, p2=0.9 -> A, B and every random mixture lose
    a, p1, p2 = 0.49, 0.05, 0.9
    print("M=2 example: A drift", 2 * a - 1, " B drift", p1 + p2 - 1,
          " AB from even capital (A on even, B on odd):", ((2 * a - 1) + (2 * p2 - 1)) / 2,
          " AB from odd capital:", ((2 * a - 1) + (2 * p1 - 1)) / 2)
