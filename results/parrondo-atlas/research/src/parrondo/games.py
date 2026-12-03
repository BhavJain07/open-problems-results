"""Exact definitions of the Parrondo games (finder side).

Capital-dependent games (Harmer & Abbott 1999), modulus M:
  game A : win with probability a                      (classic a = 1/2 - eps)
  game B : win with p1 if capital = 0 mod M, else p2   (classic p1 = 1/10 - eps, p2 = 3/4 - eps, M = 3)
  random mixture : play A with probability gamma, else B  -> coins q_i = gamma*a + (1-gamma)*p_i

History-dependent games (Parrondo, Harmer & Abbott 2000):
  game B' : coin chosen by the outcomes of the last two games
            (L,L) -> c1, (L,W) -> c2, (W,L) -> c3, (W,W) -> c4
            classic c1 = 9/10 - eps, c2 = c3 = 1/4 - eps, c4 = 7/10 - eps

The ideas and default numbers follow the lab instrument lab/fottengill-process
(src/engine/parrondo.ts, "The Fottengill Process"); the code here is a fresh
exact-arithmetic rewrite.
"""
from __future__ import annotations

from fractions import Fraction as Fr
from typing import Sequence

import sympy as sp

HALF = Fr(1, 2)


def classic(eps: Fr | int = Fr(1, 200)) -> dict:
    eps = Fr(eps)
    return {"a": HALF - eps, "p1": Fr(1, 10) - eps, "p2": Fr(3, 4) - eps, "M": 3}


def classic_history(eps: Fr | int = Fr(3, 1000)) -> dict:
    eps = Fr(eps)
    return {"a": HALF - eps, "c": [Fr(9, 10) - eps, Fr(1, 4) - eps, Fr(1, 4) - eps, Fr(7, 10) - eps]}


# ---------------------------------------------------------------- linear algebra (generic field)

def solve_stationary(P):
    """Stationary row vector of a row-stochastic matrix P (list of lists over a field)."""
    n = len(P)
    # equations: sum_i pi_i (P[i][j] - delta_ij) = 0 for j=1..n-1, sum pi = 1
    A = [[P[i][j] - (1 if i == j else 0) for i in range(n)] for j in range(1, n)]
    A.append([1] * n)
    b = [0] * (n - 1) + [1]
    return gauss(A, b)


def gauss(A, b):
    n = len(A)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        piv = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        M[c] = [x / pv for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] for i in range(n)]


def matmul(A, B):
    n, m, k = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(m)) for j in range(k)] for i in range(n)]


def vecmat(v, P):
    return [sum(v[i] * P[i][j] for i in range(len(v))) for j in range(len(P[0]))]


# ---------------------------------------------------------------- capital-dependent games

def ring_matrix(w: Sequence):
    """Transition matrix on Z_M: from i go to i+1 w.p. w[i], to i-1 w.p. 1-w[i]."""
    M = len(w)
    P = [[0 * w[0]] * M for _ in range(M)]
    P = [list(r) for r in P]
    for i in range(M):
        P[i][(i + 1) % M] = P[i][(i + 1) % M] + w[i]
        P[i][(i - 1) % M] = P[i][(i - 1) % M] + (1 - w[i])
    return P


def coins_A(a, M):
    return [a] * M


def coins_B(p1, p2, M):
    return [p1] + [p2] * (M - 1)


def coins_mix(a, p1, p2, M, gamma):
    return [gamma * a + (1 - gamma) * p for p in coins_B(p1, p2, M)]


def ring_drift(w):
    """Exact long-run mean gain per game of the ring walk with coins w (stationary method)."""
    pi = solve_stationary(ring_matrix(w))
    return sum(pi[i] * (2 * w[i] - 1) for i in range(len(w))), pi


def ring_sign_poly(w):
    """prod w - prod (1-w): has the sign of the drift (ring-current theorem)."""
    pw, pl = 1, 1
    for x in w:
        pw *= x
        pl *= (1 - x)
    return pw - pl


def periodic_drift(seq: str, a, p1, p2, M: int):
    """Exact long-run mean gain per game when games are played in the periodic order `seq`."""
    W = {"A": coins_A(a, M), "B": coins_B(p1, p2, M)}
    mats = {g: ring_matrix(W[g]) for g in "AB"}
    P = mats[seq[0]]
    for g in seq[1:]:
        P = matmul(P, mats[g])
    pi = solve_stationary(P)
    total = 0
    v = pi
    for g in seq:
        total += sum(v[i] * (2 * W[g][i] - 1) for i in range(M))
        v = vecmat(v, mats[g])
    return total / len(seq), pi


# ---------------------------------------------------------------- history-dependent games

def history_matrix(c):
    """States (prev, last) in order LL, LW, WL, WW (index = 2*prev + last, W=1).
    Coin c[s] is the win probability in state s; winning moves (prev,last)->(last,W)."""
    P = [[0 * c[0]] * 4 for _ in range(4)]
    P = [list(r) for r in P]
    for s in range(4):
        last = s & 1
        P[s][2 * last + 1] += c[s]
        P[s][2 * last + 0] += 1 - c[s]
    return P


def history_drift(c):
    pi = solve_stationary(history_matrix(c))
    return sum(pi[s] * (2 * c[s] - 1) for s in range(4)), pi


# ---------------------------------------------------------------- symbolic helpers

def sym(x):
    return sp.Rational(x.numerator, x.denominator) if isinstance(x, Fr) else sp.sympify(x)
