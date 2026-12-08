"""Compute the audit table for deployed FRI configurations (PCS-level terms).
Run: python3 deployments.py   (prints a markdown table and the Lean config block)."""
import sys, os
from fractions import Fraction as Q
sys.path.insert(0, os.path.dirname(__file__))
import fricalc as fc

P_BB = 2**31 - 2**27 + 1
P_KB = 2**31 - 2**24 + 1
P_M31 = 2**31 - 1
P_GL = 2**64 - 2**32 + 1
P_252 = 2**251 + 17 * 2**192 + 1


def folds(log_n_domain, arity_log, stop_log):
    """Fold by 2^arity_log from log domain size down to stop_log (last fold may be smaller)."""
    out = []
    cur = log_n_domain
    while cur > stop_log:
        step = min(arity_log, cur - stop_log)
        out.append(1 << step)
        cur -= step
    return out


# name, claimed bits (vendor), claim regime, FRI config
DEPLOY = []


def add(key, name, claimed, cfg):
    DEPLOY.append((key, name, claimed, cfg))


# StarkWare Stone e2e example (Stark252, no extension): 18 queries, blowup 16, PoW 24, fri_step [0,4,3]
# trace length not given -> 2^24 assumed (field terms are irrelevant at |F| ~ 2^251)
add("stone", "Stone e2e (Stark252)", 96,
    fc.FRI(F=P_252, log_inv_rate=4, trace_len=2**24, num_queries=18, folding=folds(28, 3, 6 + 4), g_query=24))
# Same rule at the on-chain minimum PoW (30): nQueries*4 + 30 >= 96 -> 17 queries
add("stone30", "SHARP L1 verifier floor (logBlowup 4, PoW 30)", 96,
    fc.FRI(F=P_252, log_inv_rate=4, trace_len=2**24, num_queries=17, folding=folds(28, 3, 10), g_query=30))
# Stwo prod (stwo-cairo): QM31, log_blowup 1, 70 queries, pow 26, fold_step 1, last layer deg 1
add("stwo", "Stwo / stwo-cairo prod (QM31)", 96,
    fc.FRI(F=P_M31**4, log_inv_rate=1, trace_len=2**24, num_queries=70, folding=folds(25, 1, 1), g_query=26))
add("stwomv", "Stwo multiverifier circuit (QM31)", 96,
    fc.FRI(F=P_M31**4, log_inv_rate=3, trace_len=2**20, num_queries=23, folding=folds(23, 4, 3), g_query=27))
# Plonky2 standard_recursion_config: Goldilocks^2, rate_bits 3, 28 queries, PoW 16, arity 16, final 2^5
add("plonky2", "Plonky2 standard_recursion_config / Lighter (GL^2)", 100,
    fc.FRI(F=P_GL**2, log_inv_rate=3, trace_len=2**20, num_queries=28, folding=folds(23, 4, 8), g_query=16))
add("starky", "Starky standard_fast_config (GL^2)", 100,
    fc.FRI(F=P_GL**2, log_inv_rate=1, trace_len=2**20, num_queries=84, folding=folds(21, 4, 6), g_query=16))
# Plonky3 FriParameters::new_benchmark (BabyBear^4 typical)
add("p3bench", "Plonky3 new_benchmark preset (BB^4)", 116,
    fc.FRI(F=P_BB**4, log_inv_rate=1, trace_len=2**22, num_queries=100, folding=folds(23, 1, 1), g_query=16))
# RISC Zero: BabyBear^4, INV_RATE 4, 50 queries, fold 16, min degree 256, no grinding, batch 283 (soundcalc)
add("risc0", "RISC Zero rv32im, po2=20 (BB^4)", 97,
    fc.FRI(F=P_BB**4, log_inv_rate=2, trace_len=2**20, num_queries=50, folding=folds(22, 4, 10), batch_size=283))
add("risc0_24", "RISC Zero rv32im, po2=24 (BB^4)", 95,
    fc.FRI(F=P_BB**4, log_inv_rate=2, trace_len=2**24, num_queries=50, folding=folds(26, 4, 10), batch_size=283))
# Miden VM: Goldilocks^2, log_blowup 3, arity 4, final degree 128, 27 queries, query PoW 17, folding PoW 4
add("miden", "Miden VM (GL^2), height 2^20", 96,
    fc.FRI(F=P_GL**2, log_inv_rate=3, trace_len=2**20, num_queries=27, folding=folds(23, 2, 10),
           g_query=17, g_commit=4))
# Airbender: M31^4, rate 1/2, 87 queries, query PoW 28, folding PoW 5, folds [16,16,16,8,8], trace 2^24, batch 1225
add("airbender", "ZKsync Airbender 100-bit cfg (M31^4)", 100,
    fc.FRI(F=P_M31**4, log_inv_rate=1, trace_len=2**24, num_queries=87, folding=[16, 16, 16, 8, 8],
           g_query=28, g_commit=5, batch_size=1225))
# Boojum: Goldilocks^2, lde 2, security target 100, pow 0 -> 100 queries (query count UNVERIFIED)
add("boojum", "ZKsync Era Boojum (GL^2), 100 queries assumed", 100,
    fc.FRI(F=P_GL**2, log_inv_rate=1, trace_len=2**20, num_queries=100, folding=folds(21, 3, 4)))
# SP1 core: KoalaBear^4, log_blowup 2, 124 queries, PoW 16 (UDR-sized; Basefold dense PCS approximated as FRI)
add("sp1", "SP1 Hypercube core (KB^4) [Basefold approx. as FRI]", 100,
    fc.FRI(F=P_KB**4, log_inv_rate=2, trace_len=2**22, num_queries=124, folding=folds(24, 1, 4), g_query=16))


def best_jbr(c):
    return fc.fri_best_jbr(c)


def row(key, name, claimed, c):
    udr_bits, udr_min, udr_sum = fc.summarize(fc.fri_errors(c, fc.Regime("UDR", n0=c.trace_len << c.log_inv_rate)))
    eta, jmin, jsum, _ = best_jbr(c)
    return dict(key=key, name=name, claimed=claimed, conj=fc.conj_bits(c), ldc=fc.ldc_query_bits(c),
                udr=udr_min, udr_sum=udr_sum, jbr=jmin, jbr_sum=jsum, eta=eta,
                ceil=fc.johnson_query_ceiling(c), udr_q=udr_bits["query"])


if __name__ == "__main__":
    rows = [row(*d) for d in DEPLOY]
    print("| system | claimed | toy-conj | CS25-revised (query) | UDR (rbr/sum) | JBR best (rbr/sum) | eta | Johnson ceiling |")
    print("|---|---|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['name']} | {r['claimed']} | {r['conj']} | {r['ldc']} | {r['udr']}/{r['udr_sum']} | "
              f"{r['jbr']}/{r['jbr_sum']} | {r['eta']} | {r['ceil']} |")
    if "--lean" in sys.argv:
        for (key, name, claimed, c), r in zip(DEPLOY, rows):
            print(key, c.folding, r["eta"])
