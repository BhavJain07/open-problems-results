"""Exact rational Laplacian tools (Fractions only, no floating point).

Graph input: graph6 string or multig -T line "n e  a b m  a b m ...".
"""
from fractions import Fraction as F
from collections import deque


def parse(s):
    s = s.strip()
    if s[0].isdigit():
        t = list(map(int, s.split()))
        n, e = t[0], t[1]
        A = [[0] * n for _ in range(n)]
        for k in range(e):
            a, b, m = t[2 + 3 * k: 5 + 3 * k]
            A[a][b] += m
            A[b][a] += m
        return A
    n = ord(s[0]) - 63
    bits = []
    for ch in s[1:]:
        x = ord(ch) - 63
        bits += [(x >> (5 - i)) & 1 for i in range(6)]
    A = [[0] * n for _ in range(n)]
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                A[i][j] = A[j][i] = 1
            k += 1
    return A


def laplacian(A):
    n = len(A)
    return [[(sum(A[i]) if i == j else -A[i][j]) for j in range(n)] for i in range(n)]


def inverse(M):
    n = len(M)
    a = [[F(x) for x in row] + [F(int(i == j)) for j in range(n)] for i, row in enumerate(M)]
    det = F(1)
    for k in range(n):
        p = next((i for i in range(k, n) if a[i][k] != 0), None)
        if p is None:
            return None, F(0)
        if p != k:
            a[k], a[p] = a[p], a[k]
            det = -det
        piv = a[k][k]
        det *= piv
        a[k] = [x / piv for x in a[k]]
        for i in range(n):
            if i != k and a[i][k] != 0:
                f = a[i][k]
                a[i] = [x - f * y for x, y in zip(a[i], a[k])]
    return [row[n:] for row in a], det


def analyse(A):
    """Return dict with exact R matrix, tau (spanning trees), sumR, distances, walks."""
    n = len(A)
    L = laplacian(A)
    M = [[F(L[i][j]) + F(1, n) for j in range(n)] for i in range(n)]
    Minv, det = inverse(M)
    if Minv is None:
        return None
    tau = det / n
    assert tau.denominator == 1
    R = [[Minv[i][i] + Minv[j][j] - 2 * Minv[i][j] for j in range(n)] for i in range(n)]
    D = []
    for s in range(n):
        d = [-1] * n
        d[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for v in range(n):
                if A[u][v] and d[v] < 0:
                    d[v] = d[u] + 1
                    q.append(v)
        D.append(d)
    sumR = sum(R[i][j] for i in range(n) for j in range(i + 1, n))
    return dict(n=n, R=R, D=D, tau=int(tau), sumR=sumR)


def walks(A, upto):
    n = len(A)
    P = [row[:] for row in A]
    W = {}
    for m in range(2, upto + 1):
        P = [[sum(P[i][k] * A[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
        W[m] = sum(P[i][i] for i in range(n))
    return [W[m] for m in range(2, upto + 1)]


def charpoly_lambda2_bracket(A):
    """Exact char poly of Laplacian (Faddeev-LeVerrier) for E-criterion comparisons."""
    n = len(A)
    L = [[F(x) for x in row] for row in laplacian(A)]
    c = [F(1)]
    Mk = [[F(0)] * n for _ in range(n)]
    I = [[F(int(i == j)) for j in range(n)] for i in range(n)]
    for k in range(1, n + 1):
        Mk = [[sum(L[i][t] * Mk[t][j] for t in range(n)) + c[-1] * I[i][j] for j in range(n)] for i in range(n)]
        LM = [[sum(L[i][t] * Mk[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
        c.append(-sum(LM[i][i] for i in range(n)) / k)
    return c  # det(xI - L) = sum c[k] x^(n-k)
