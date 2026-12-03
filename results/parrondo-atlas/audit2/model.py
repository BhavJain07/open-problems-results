"""Independent model of the classic Harmer-Abbott games (M=3), written from scratch.

State i = X mod 3. Game s: from i go to i+1 w.p. w_s(i), to i-1 w.p. 1-w_s(i).
A: w = 1/2 - e at every state.  B: w(0) = 1/10 - e, w(1) = w(2) = 3/4 - e.
Row-stochastic P_s; belief update pi' = pi P_s; expected step gain pi . r_s, r_s = 2 w_s - 1.
"""
import sympy as sp

E = sp.Symbol("e")


def coins(s, e):
    if s == "A":
        a = sp.Rational(1, 2) - e
        return [a, a, a]
    return [sp.Rational(1, 10) - e, sp.Rational(3, 4) - e, sp.Rational(3, 4) - e]


def P(s, e):
    w = coins(s, e)
    M = sp.zeros(3, 3)
    for i in range(3):
        M[i, (i + 1) % 3] += w[i]
        M[i, (i - 1) % 3] += 1 - w[i]
    return M


def r(s, e):
    return sp.Matrix([2 * x - 1 for x in coins(s, e)])


def drift(word, e):
    """Exact long-run average gain of the periodic pattern `word` at edge e
    (e may be a Rational or the Symbol E). Stationary law of the one-period
    product chain started at phase 0, then average the per-phase expected gains."""
    Pc = sp.eye(3)
    for s in word:
        Pc = Pc * P(s, e)
    # stationary row vector: pi (Pc - I) = 0, sum pi = 1
    A = (Pc - sp.eye(3)).T
    A = A.row_insert(3, sp.Matrix([[1, 1, 1]]))
    b = sp.Matrix([0, 0, 0, 1])
    # solve with two balance equations + normalisation (rank of Pc-I is 2 for irreducible Pc)
    M = sp.Matrix([list(A.row(0)), list(A.row(1)), [1, 1, 1]])
    pi = M.LUsolve(sp.Matrix([0, 0, 1])).T
    pi = sp.simplify(pi) if e == E else pi
    # verify stationarity exactly
    chk = pi * Pc - pi
    if e == E:
        assert all(sp.simplify(x) == 0 for x in chk)
    else:
        assert all(x == 0 for x in chk), chk
    tot = 0
    cur = pi
    for s in word:
        tot += (cur * r(s, e))[0]
        cur = cur * P(s, e)
    g = tot / len(word)
    return sp.cancel(sp.together(g)) if e == E else g
