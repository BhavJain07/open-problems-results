"""
Exact-rational soundness calculator for FRI / STIR / WHIR (reference implementation).

Mirrors Formal/FRIAudit/Calc.lean term by term so that every number can be cross-checked.
All arithmetic is over fractions.Fraction; irrational quantities (sqrt(rho) for odd log
inverse rate) are replaced by rational enclosures chosen so that every reported error is an
UPPER bound on the published formula (hence every reported bit count is a LOWER bound on the
security the formula certifies).

Regimes
  UDR   : BCHKS25 (ePrint 2025/2055) Thm 1.3 / Cor 1.4 / Thm 4.1, proximity
          theta = delta/2 - 3/(delta n) with delta = 1 - rho  (Cor 1.4 range), list size 1,
          linear CA error (theta n + 1)/|F|, curve ("powers") error M (theta n + 1)/|F|.
  JBR   : BCHKS25 Thm 1.5 / Thm 4.2 (m uses sqrt(rho)/(2 eta), typo in Thm 4.2 per soundcalc),
          proximity theta = 1 - sqrt(rho) - eta, list size 1/(2 eta sqrt(rho)).
  JBR20 : BCIKS20 Thm 5.1 (old n^2 bound) -- for comparison with Winterfell / ethSTARK doc.
  CONJ  : the pre-Nov-2025 "ethSTARK conjecture" style accounting: per-query error rho,
          commit/batching errors ignored except a field term. Refuted in its general
          up-to-capacity form (CS25, DG25, BCHKS25); kept only to reproduce vendors' claims.
  LDC   : CS25's *revised* conjecture (open): proximity up to list-decoding capacity,
          H_q(delta) <= 1 - rho - eta; using H_q(delta) <= delta + 1/log2 q we take
          theta = 1 - rho - 1/floor(log2 q) - eta.  Query term only.
"""
from fractions import Fraction as Q
from dataclasses import dataclass, field
from typing import Optional

# sqrt(2) enclosure shared with the Lean file (S2LB^2 <= 2 <= S2UB^2 is a Lean theorem).
S2LB = Q(1414213562373095048, 10 ** 18)
S2UB = Q(1414213562373095049, 10 ** 18)


def _log_inv(x: Q) -> int:
    assert x.numerator == 1 and x.denominator & (x.denominator - 1) == 0, "rates must be 2^-b"
    return x.denominator.bit_length() - 1


def sqrt_lb(x: Q) -> Q:
    """Rational lower bound on sqrt(2^-b) (exact for even b)."""
    b = _log_inv(x)
    if b % 2 == 0:
        return Q(1, 1 << (b // 2))
    return S2LB / (1 << ((b + 1) // 2))


def sqrt_ub(x: Q) -> Q:
    b = _log_inv(x)
    if b % 2 == 0:
        return Q(1, 1 << (b // 2))
    return S2UB / (1 << ((b + 1) // 2))


def sec_bits(eps: Q) -> int:
    """Largest k with eps <= 2^-k  (eps > 0). Equals floor(log2(1/eps))."""
    assert eps > 0
    if eps >= 1:
        return 0
    inv = 1 / eps
    fl = inv.numerator // inv.denominator
    return fl.bit_length() - 1


def grind(eps: Q, g: int) -> Q:
    return eps / (1 << g)


def qceil(x: Q) -> int:
    return -((-x.numerator) // x.denominator)


# ---------------------------------------------------------------------------
# Regimes. Each regime returns (theta, list_size_ub, lin_err(rho, dim) ).
# rho is given exactly as 1/2^b.  n = dim * 2^b.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Regime:
    kind: str                       # "UDR" | "JBR" | "JBR20"
    eta: Optional[Q] = None         # gap to Johnson radius (JBR*); if None use soundcalc default
    n0: Optional[int] = None        # UDR only: initial domain size. If set, one global proximity
                                    # theta0 = delta/2 - 3/(delta n0) is used for every round and
                                    # smaller codes fall back to BCIKS20 Thm 4.1 (error M n/|F|).
                                    # If None: per-code theta (soundcalc-compatible mode).

    def name(self):
        return self.kind if self.eta is None else f"{self.kind}(eta={self.eta})"


def default_eta(b: int, F: int) -> Q:
    """soundcalc default gap: max(rho/20, sqrt(rho)/100) (|F| <= 2^150) else sqrt(rho)/100.
    We use the rational lower enclosure of sqrt so eta is exactly representable."""
    rho = Q(1, 1 << b)
    s = sqrt_lb(rho)
    if F > (1 << 150):
        return s / 100
    return max(rho / 20, s / 100)


def theta(reg: Regime, b: int, dim: int, F: int) -> Q:
    rho = Q(1, 1 << b)
    n = Q(dim) * (1 << b)
    if reg.kind == "UDR":
        delta = 1 - rho
        nn = Q(reg.n0) if reg.n0 is not None else n
        assert delta * delta * nn >= 18, "BCHKS25 Cor 1.4 needs delta >= 3 sqrt(2)/sqrt(n)"
        return delta / 2 - Q(3) / (delta * nn)
    eta = reg.eta if reg.eta is not None else default_eta(b, F)
    return 1 - sqrt_ub(rho) - eta  # conservative: smaller theta than 1 - sqrt(rho) - eta


def _eta_lb(reg, b, dim, F):
    rho = Q(1, 1 << b)
    th = theta(reg, b, dim, F)
    # true eta = 1 - sqrt(rho) - theta >= 1 - sqrt_ub - theta
    e = 1 - sqrt_ub(rho) - th
    assert e > 0
    return e


def list_size(reg: Regime, b: int, dim: int, F: int) -> Q:
    if reg.kind == "UDR":
        return Q(1)
    rho = Q(1, 1 << b)
    return 1 / (2 * _eta_lb(reg, b, dim, F) * sqrt_lb(rho))


def m_param(reg, b, dim, F) -> int:
    rho = Q(1, 1 << b)
    return max(qceil(sqrt_ub(rho) / (2 * _eta_lb(reg, b, dim, F))), 3)


def lin_err(reg: Regime, b: int, dim: int, F: int) -> Q:
    """Upper bound on a/|F| for lines (M = 1)."""
    rho = Q(1, 1 << b)
    n = Q(dim) * (1 << b)
    th = theta(reg, b, dim, F)
    if reg.kind == "UDR":
        delta = 1 - rho
        if reg.n0 is None or (delta * delta * n >= 18 and th <= delta / 2 - Q(3) / (delta * n)):
            return (th * n + 1) / F          # BCHKS25 Cor 1.4 / Thm 4.1
        return n / F                         # BCIKS20 Thm 4.1 (any theta < delta/2)
    m = m_param(reg, b, dim, F)
    mh = Q(2 * m + 1, 2)
    sl = sqrt_lb(rho)
    if reg.kind == "JBR":
        a = (2 * mh ** 5 + 3 * mh * th * rho) / (3 * rho * sl) * n + mh / sl
        return a / F
    if reg.kind == "JBR20":
        a = mh ** 7 / (3 * rho * sl) * n * n
        return a / F
    raise ValueError(reg.kind)


def pow_err(reg, b, dim, F, num_functions: int) -> Q:
    """Curve batching with powers 1, r, ..., r^{M}, M = num_functions - 1."""
    return lin_err(reg, b, dim, F) * (num_functions - 1)


# ---------------------------------------------------------------------------
# FRI (+ optional DEEP-ALI), soundcalc-compatible decomposition
# ---------------------------------------------------------------------------

@dataclass
class FRI:
    F: int                      # |extension field| (field from which challenges are drawn)
    log_inv_rate: int           # b, rho = 2^-b
    trace_len: int              # dimension of the committed code (power of 2)
    num_queries: int
    folding: list               # folding factors per round
    batch_size: int = 1
    power_batching: bool = True
    g_query: int = 0
    g_commit: int = 0           # per folding round
    g_batch: int = 0
    # DEEP-ALI (Ha22 Thm 8); None -> omitted (then the result is an UPPER bound on proven bits)
    num_constraints: Optional[int] = None
    air_max_degree: Optional[int] = None
    max_combo: Optional[int] = None
    g_deep: int = 0


def fri_errors(c: FRI, reg: Regime) -> dict:
    b, T, F = c.log_inv_rate, c.trace_len, c.F
    errs = {}
    if c.batch_size > 1:
        e = pow_err(reg, b, T, F, c.batch_size) if c.power_batching else lin_err(reg, b, T, F)
        errs["batching"] = grind(e, c.g_batch)
    acc = 1
    for i, f in enumerate(c.folding):
        acc *= f
        dim = Q(T, acc)
        errs[f"commit{i+1}"] = grind(pow_err(reg, b, dim, F, f), c.g_commit)
    th = theta(reg, b, T, F)
    errs["query"] = grind((1 - th) ** c.num_queries, c.g_query)
    if c.num_constraints is not None:
        L = list_size(reg, b, T, F)
        n = Q(T) * (1 << b)
        errs["ALI"] = L * c.num_constraints / F
        errs["DEEP"] = grind(L * (c.air_max_degree * (T + c.max_combo - 1) + (T - 1)) / (F - T - n), c.g_deep)
    return errs


def summarize(errs: dict):
    bits = {k: sec_bits(v) for k, v in errs.items()}
    total_min = min(bits.values())                 # round-by-round (soundcalc convention)
    total_sum = sec_bits(sum(errs.values()))       # union bound over all rounds
    return bits, total_min, total_sum


def fri_best_jbr(c: FRI, etas=None):
    """Try a grid of eta (gap to Johnson radius); each eta gives a valid bound; return best."""
    rho = Q(1, 1 << c.log_inv_rate)
    if etas is None:
        s = sqrt_lb(rho)
        etas = [s * Q(k, 1000) for k in (1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 75, 100, 150, 200)]
    best = None
    for eta in etas:
        reg = Regime("JBR", eta)
        try:
            bits, tmin, tsum = summarize(fri_errors(c, reg))
        except AssertionError:
            continue
        if best is None or tmin > best[1]:
            best = (eta, tmin, tsum, bits)
    return best


def conj_bits(c: FRI) -> int:
    """ethSTARK-conjecture accounting: s*log2(1/rho) + grinding (query term only)."""
    return c.num_queries * c.log_inv_rate + c.g_query


def ldc_query_bits(c: FRI, eta: Q = Q(0)) -> int:
    """CS25 revised (open) conjecture, query term only: theta = 1 - rho - 1/floor(log2|F|) - eta."""
    rho = Q(1, 1 << c.log_inv_rate)
    lg = c.F.bit_length() - 1
    th = 1 - rho - Q(1, lg) - eta
    return sec_bits(grind((1 - th) ** c.num_queries, c.g_query))


def johnson_query_ceiling(c: FRI) -> int:
    """Upper bound on ANY Johnson-regime proof via the query term: per-query error > sqrt(rho)."""
    rho = Q(1, 1 << c.log_inv_rate)
    return sec_bits(grind(sqrt_lb(rho) ** c.num_queries, c.g_query))


# ---------------------------------------------------------------------------
# STIR (Lemma 5.4 of ACFY24 as decomposed in soundcalc) and WHIR (Thm 5.2 of ACFY25)
# ---------------------------------------------------------------------------

@dataclass
class STIR:
    F: int
    log_degree: int                 # m_0
    log_inv_rate: int               # b_0; b_{i+1} = b_i + k_i - 1 (domain halves each iteration)
    folding: list                   # k_i (log2 folding) for i = 0..M-1
    num_queries: list               # t_i
    num_ood: list                   # s_i for i = 1..M-1  (len M-1)
    batch_size: int = 1
    power_batching: bool = True
    g_batch: int = 0
    g_fold: int = 0
    g_queries: list = field(default_factory=list)
    g_ood: list = field(default_factory=list)


def stir_errors(c: STIR, reg: Regime) -> dict:
    M = len(c.folding)
    logdeg = [c.log_degree]
    rates = [c.log_inv_rate]
    for i in range(M - 1):
        logdeg.append(logdeg[-1] - c.folding[i])
        rates.append(rates[-1] + c.folding[i] - 1)
    gq = c.g_queries or [0] * M
    go = c.g_ood or [0] * (M - 1)

    def code(i, folded):
        d = logdeg[i] - (c.folding[i] if folded else 0)
        return rates[i], 1 << d

    def delta(i):
        return min(theta(reg, *code(i, f), c.F) for f in (False, True))

    def efold(i):
        b, d = code(i, True)
        return pow_err(reg, b, d, c.F, 1 << c.folding[i])

    errs = {}
    if c.batch_size > 1:
        b, d = code(0, False)
        e = pow_err(reg, b, d, c.F, c.batch_size) if c.power_batching else lin_err(reg, b, d, c.F)
        errs["batching"] = grind(e, c.g_batch)
    errs["fold0"] = grind(efold(0), c.g_fold)
    for i in range(1, M):
        b, d = code(i, False)
        L = list_size(reg, b, d, c.F)
        s = c.num_ood[i - 1]
        nd = d << b
        errs[f"ood{i}"] = grind(L * L / 2 * (Q(d, c.F - nd)) ** s, go[i - 1])
        t = c.num_queries[i - 1]
        e = (1 - delta(i - 1)) ** t + pow_err(reg, b, d, c.F, t + s) + efold(i)
        errs[f"shift{i}"] = grind(e, gq[i - 1])
    errs["fin"] = grind((1 - delta(M - 1)) ** c.num_queries[-1], gq[-1])
    return errs


@dataclass
class WHIR:
    F: int
    log_degree: int
    log_inv_rate: int
    folding: list                   # k_i per iteration (len M)
    num_queries: list               # t_i (len M)
    num_ood: list                   # w_i (len M-1)
    constraint_degree: int = 3
    batch_size: int = 1
    power_batching: bool = True
    g_batch: int = 0
    g_fold: list = None             # per iteration, per round
    g_queries: list = None
    g_ood: list = None


def whir_errors(c: WHIR, reg: Regime) -> dict:
    M = len(c.folding)
    logdeg = [c.log_degree]
    rates = [c.log_inv_rate]
    for i in range(M):
        logdeg.append(logdeg[-1] - c.folding[i])
        rates.append(rates[-1] + c.folding[i] - 1)   # WHIR: domain halves, degree / 2^k
    gf = c.g_fold or [[0] * k for k in c.folding]
    gq = c.g_queries or [0] * M
    go = c.g_ood or [0] * (M - 1)

    def code(i, s):
        return rates[i], 1 << (logdeg[i] - s)

    def delta(i):
        return min(theta(reg, *code(i, s), c.F) for s in range(c.folding[i] + 1))

    def efold(i, s):
        b, d = code(i, s)
        L = list_size(reg, b, d, c.F)
        return grind(c.constraint_degree * L / c.F + pow_err(reg, b, d, c.F, 2), gf[i][s - 1])

    errs = {}
    if c.batch_size > 1:
        b, d = code(0, 0)
        e = pow_err(reg, b, d, c.F, c.batch_size) if c.power_batching else lin_err(reg, b, d, c.F)
        errs["batching"] = grind(e, c.g_batch)
    for s in range(1, c.folding[0] + 1):
        errs[f"fold0.{s}"] = efold(0, s)
    for i in range(1, M):
        b, d = code(i, 0)
        L = list_size(reg, b, d, c.F)
        w = c.num_ood[i - 1]
        errs[f"ood{i}"] = grind(L * L * (Q(d, 2 * c.F)) ** w, go[i - 1])
        t = c.num_queries[i - 1]
        errs[f"shift{i}"] = grind((1 - delta(i - 1)) ** t + L * (t + 1) / c.F, gq[i - 1])
        for s in range(1, c.folding[i] + 1):
            errs[f"fold{i}.{s}"] = efold(i, s)
    errs["fin"] = grind((1 - delta(M - 1)) ** c.num_queries[-1], gq[-1])
    return errs
