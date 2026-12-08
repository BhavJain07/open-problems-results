"""Emit and independently verify exact Farkas certificates for every finding.

Linear families (A, C, D1, D2).  Variables x_j with box l_j <= x_j <= u_j (from the printed
token and its half-ulp) and one linear relation  a.x = 0  (A, D)  or  a.x <= 0  (C, one side).
Certificate: multiplier lam on the relation (lam = +-1 for '=', lam = 1 for '<='), and for
every j the bound multiplier mu_j = |lam a_j| attached to the upper bound if lam a_j < 0,
to the lower bound if lam a_j > 0.  Summing  lam*(a.x) - sum mu_j*(bound_j)  gives the
contradiction  0 >= slack > 0  with slack = sum_j min-over-box(lam a_j x_j) > 0.  We print
the vector (lam, mu) and the slack as exact rationals.

Family B (bilinear: K * (R ln10) * T = -1000 G) gets an interval certificate: the exact
rational corner values of -1000 G / (P T) over G-box x P-box, P = R ln10 in
[8.3142*2.302585092, 8.3146*2.302585094], and the printed K-box; the two intervals are
disjoint.  (The Lean proof uses McCormick products instead.)
"""
import json, os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(os.path.join(HERE, "..", "results.json")))


def tokval(tok):
    tok = tok.strip()
    neg = tok.startswith("-")
    t = tok.lstrip("+-")
    ip, _, fp = t.partition(".")
    v = F(int(ip or "0") * 10 ** len(fp) + int(fp or "0"), 10 ** len(fp))
    return -v if neg else v


def linear_cert(coefs, toks, halfs, kind):
    """kind '=' or '<='.  returns (lam, mus, slack) with slack > 0, or None."""
    for lam in ([F(1), F(-1)] if kind == "=" else [F(1)]):
        # need min over box of lam*(a.x) > 0 while the relation forces lam*(a.x) = 0 (or <= 0, lam=1)
        slack = F(0)
        mus = []
        for a, t, h in zip(coefs, toks, halfs):
            c = lam * a
            v = tokval(t)
            lo = c * (v - h) if c > 0 else c * (v + h)
            slack += lo
            mus.append(("lower" if c > 0 else "upper", str(abs(c))))
        if slack > 0:
            return lam, mus, slack
    return None


def main():
    out = []
    PLO, PHI = F("8.3142") * F("2.302585092"), F("8.3146") * F("2.302585094")
    for fam in ["A", "B", "C", "D1", "D2"]:
        for b in res[fam]["bad"]:
            rec = dict(family=fam, table=b["table"], formula=b["formula"],
                       T=b.get("T", b.get("T1")), T2=b.get("T2"))
            if fam == "A":
                T = tokval(b["T"])
                (_, s, us), (_, g, ug), (_, h, uh) = b["vars"]
                coefs, toks, halfs = [F(-1), F(1), F(1000) / T], [s, g, h], [F(us), F(ug), F(uh)]
                rel = "gef - S + (1000/T) dH = 0"
                c = linear_cert(coefs, toks, halfs, "=")
            elif fam == "C":
                (_, s1, u1), (_, s2, u2), (_, h1, w1), (_, h2, w2) = b["vars"]
                T1, T2 = F(b["T1lo"]), F(b["T2hi"])
                toks, halfs = [s1, s2, h1, h2], [F(u1), F(u2), F(w1), F(w2)]
                if b["side"].startswith("lower"):   # T1 (S2-S1) - 1000(H2-H1) <= 0
                    coefs = [-T1, T1, F(1000), F(-1000)]
                    rel = "T1 (S2-S1) - 1000 (H2-H1) <= 0"
                else:                               # 1000(H2-H1) - T2 (S2-S1) <= 0
                    coefs = [T2, -T2, F(-1000), F(1000)]
                    rel = "1000 (H2-H1) - T2 (S2-S1) <= 0"
                c = linear_cert(coefs, toks, halfs, "<=")
            elif fam in ("D1", "D2"):
                coefs = [F(x[1]) for x in b["lin"]]
                toks = [x[2] for x in b["lin"]]
                halfs = [F(x[3]) for x in b["lin"]]
                rel = " + ".join(f"({x[1]})*{x[0]}" for x in b["lin"]) + " = 0"
                c = linear_cert(coefs, toks, halfs, "=")
            else:  # B
                (_, g, ug), (_, k, uk) = b["vars"]
                T = tokval(b["T"])
                gv, kv = tokval(g), tokval(k)
                ug, uk = F(ug), F(uk)
                corners = [-1000 * gg / (P * T) for gg in (gv - ug, gv + ug) for P in (PLO, PHI)]
                lo, hi = min(corners), max(corners)
                klo, khi = kv - uk, kv + uk
                ok = lo > khi or hi < klo
                rec.update(relation="K*(R ln10)*T = -1000 G", K_box=[str(klo), str(khi)],
                           implied_K_range=[str(lo), str(hi)],
                           slack=str(lo - khi if lo > khi else klo - hi), verified=ok)
                out.append(rec)
                continue
            if c is None:
                rec.update(verified=False)
            else:
                lam, mus, slack = c
                rec.update(relation=rel, variables=toks, half_ulps=[str(h) for h in halfs],
                           coefficients=[str(a) for a in coefs], lam=str(lam), bound_multipliers=mus,
                           slack=str(slack), verified=True)
            out.append(rec)
    json.dump(out, open(os.path.join(HERE, "..", "certificates.json"), "w"), indent=1)
    nv = sum(1 for r in out if r["verified"])
    print(f"certificates: {len(out)}, verified: {nv}")


if __name__ == "__main__":
    main()
