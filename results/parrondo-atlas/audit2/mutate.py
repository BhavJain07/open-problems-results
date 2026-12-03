"""Mutation tests: the checker must reject corrupted certificates."""
import json, copy, sympy as sp
import check_cert as cc
from model import E, drift
cc.GSYM["ABABB"] = drift("ABABB", E); cc.GSYM["ABABABB"] = drift("ABABABB", E)
pd = json.load(open(cc.CERTS + "openloop_param.json"))
iv = pd["parts"][0]["intervals"][0]
def run(ivx, word="ABABB", delta=0):
    try:
        cc.check_interval(ivx, word, delta); return "ACCEPTED"
    except AssertionError as e:
        return "rejected (%s)" % (str(e)[:60])
print("original:", run(iv))
# 1. claim g smaller by 1e-7 (consistently in g_num and in the target) -> sign check must fail
m = copy.deepcopy(iv); d = sp.Rational(1, 10**7)
Q = cc.poly(iv["Q"]); g = cc.poly(iv["g_num"]) - Q * d
m["g_num"] = [str(c) for c in reversed(g.all_coeffs())]
print("g - 1e-7:", run(m, delta=-d))
# 2. claim larger g (g+1e-6) -> must still pass (weaker statement) 
m2 = copy.deepcopy(iv); g2 = cc.poly(iv["g_num"]) + Q * sp.Rational(1, 10**6)
m2["g_num"] = [str(c) for c in reversed(g2.all_coeffs())]
print("g + 1e-6 (weaker, should pass):", run(m2, delta=sp.Rational(1, 10**6)))
# 3. drop a vector from the convex weights: move lam mass of first lam row onto c_0
m3 = copy.deepcopy(iv)
for row in m3["rows"]:
    if "lam" in row:
        row["lam"] = ["1"] + ["0"] * (len(row["lam"]) - 1); break
print("corrupted lambda:", run(m3))
# 4. wrong interval: use certificate of interval 0 on ABABABB's range
m4 = copy.deepcopy(iv); m4["e0"], m4["e1"] = "47/500", "97/1000"
print("interval-0 cert on [0.094,0.097]:", run(m4))
