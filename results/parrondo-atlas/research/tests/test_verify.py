from fractions import Fraction as Fr

from parrondo import games as G
from parrondo import verify


def test_baseline_reproduction():
    c = G.classic(Fr(0))
    d, pi = G.ring_drift(G.coins_B(c["p1"], c["p2"], 3))
    assert d == 0 and pi[0] == Fr(5, 13)
    d, pi = G.ring_drift(G.coins_mix(c["a"], c["p1"], c["p2"], 3, Fr(1, 2)))
    assert pi[0] == Fr(245, 709) and (1 + d) / 2 == Fr(727, 1418)
    c = G.classic(Fr(1, 200))
    dB, piB = G.ring_drift(G.coins_B(c["p1"], c["p2"], 3))
    assert abs(float(piB[0]) - 0.3836) < 5e-5 and dB < 0


def test_verify_all_pass():
    assert verify.main()
