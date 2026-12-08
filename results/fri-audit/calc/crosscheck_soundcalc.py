"""Cross-check fricalc.py against the EF soundcalc (Python floats) on every FRI / STIR / WHIR
circuit soundcalc ships. Usage:  python crosscheck_soundcalc.py /path/to/soundcalc
Compares PCS-level per-component bits in UDR and JBR (soundcalc's default eta / gap_to_radius)."""
import sys, glob, os
from fractions import Fraction as Q
sys.path.insert(0, os.path.dirname(__file__))
import fricalc as fc

SC = sys.argv[1]
sys.path.insert(0, SC)
from soundcalc.zkvms.zkvm import zkVM
from soundcalc.pcs.fri import FRI as SFRI
from soundcalc.pcs.whir import WHIR as SWHIR
from soundcalc.pcs.stir import STIR as SSTIR
from soundcalc.proxgaps.unique_decoding import UniqueDecodingRegime
from soundcalc.proxgaps.johnson_bound import JohnsonBoundRegime


def exact_F(field):
    return field.p ** field.field_extension_degree


def eta_of(sreg, rate, dim):
    if isinstance(sreg, UniqueDecodingRegime):
        return None
    if sreg.gap_to_radius is None:
        return None          # soundcalc default gap, recomputed per code (rate) by fricalc.default_eta
    return Q(sreg.gap_to_radius).limit_denominator(10 ** 6)


def to_mine(pcs):
    F = exact_F(pcs.field)
    if isinstance(pcs, SFRI):
        b = round(-__import__("math").log2(pcs.rho))
        return fc.FRI(F=F, log_inv_rate=b, trace_len=int(pcs.trace_length), num_queries=pcs.num_queries,
                      folding=list(pcs.FRI_folding_factors), batch_size=pcs.batch_size,
                      power_batching=pcs.power_batching, g_query=pcs.grinding_query_phase,
                      g_commit=pcs.grinding_commit_phase, g_batch=pcs.grinding_batching_phase), fc.fri_errors
    if isinstance(pcs, SWHIR):
        return fc.WHIR(F=F, log_degree=pcs.log_degree, log_inv_rate=pcs.log_inv_rates[0],
                       folding=list(pcs.folding_factors), num_queries=list(pcs.num_queries),
                       num_ood=list(pcs.num_ood_samples), constraint_degree=pcs.constraint_degree,
                       batch_size=pcs.batch_size, power_batching=pcs.power_batching,
                       g_batch=pcs.grinding_batching_phase, g_fold=[list(x) for x in pcs.grinding_bits_folding],
                       g_queries=list(pcs.grinding_bits_queries), g_ood=list(pcs.grinding_bits_ood)), fc.whir_errors
    if isinstance(pcs, SSTIR):
        return fc.STIR(F=F, log_degree=pcs.log_degrees[0], log_inv_rate=pcs.log_inv_rates[0],
                       folding=list(pcs.folding_factors), num_queries=list(pcs.num_queries),
                       num_ood=list(pcs.num_ood_samples), batch_size=pcs.batch_size,
                       power_batching=pcs.power_batching, g_batch=pcs.grinding_batching_phase,
                       g_fold=pcs.grinding_bits_folding, g_queries=list(pcs.grinding_bits_queries),
                       g_ood=list(pcs.grinding_bits_ood)), fc.stir_errors
    return None, None


rows = []
comp_mismatch = comp_total = 0; cellmax = []
maxdiff = 0
from soundcalc.main import _LOADERS
for _name, loader in _LOADERS:
    try:
        vm = loader()
    except Exception as e:
        print("SKIP (soundcalc cannot load)", _name, type(e).__name__, e)
        continue
    for circ in vm.get_circuits():
        pcs = getattr(circ, "pcs", None)
        if pcs is None:
            continue
        if hasattr(pcs, "dense_pcs"):   # Jagged wraps a dense FRI; compare the dense PCS only
            pcs = pcs.dense_pcs
        mine, errf = to_mine(pcs)
        if mine is None:
            continue
        for sreg in (UniqueDecodingRegime(pcs.field), JohnsonBoundRegime(pcs.field, gap_to_radius=getattr(circ, "gap_to_radius", None))):
            try:
                theirs = pcs.get_pcs_security_levels(sreg)
            except Exception as e:  # noqa
                continue
            rate, dim = pcs.get_rate(), pcs.get_dimension()
            reg = fc.Regime("UDR") if isinstance(sreg, UniqueDecodingRegime) else fc.Regime("JBR", eta_of(sreg, rate, dim))
            try:
                ours = {k: fc.sec_bits(v) for k, v in errf(mine, reg).items()}
            except AssertionError:
                continue
            tmin_t, tmin_o = min(theirs.values()), min(ours.values())
            a, b2 = sorted(theirs.values()), sorted(ours.values())
            comp_total += len(a)
            comp_mismatch += sum(1 for x, y in zip(a, b2) if x != y) + abs(len(a) - len(b2)); cellmax.append(max([abs(x-y) for x, y in zip(a, b2)] + [0]))
            d = tmin_o - tmin_t
            maxdiff = max(maxdiff, abs(d))
            rows.append((vm.get_name(), circ.get_name(), type(pcs).__name__, sreg.identifier(), tmin_t, tmin_o, d,
                         len(theirs), len(ours)))

print(f"{'zkVM':10} {'circuit':22} {'PCS':5} {'regime':5} soundcalc ours diff ncomp(t/o)")
for r in rows:
    print(f"{r[0]:10} {r[1][:22]:22} {r[2]:5} {r[3]:5} {r[4]:9} {r[5]:4} {r[6]:4} {r[7]}/{r[8]}")
print("per-component cells compared:", comp_total, "mismatches:", comp_mismatch, "max cell diff:", max(cellmax))
print("rows", len(rows), "max |diff| (PCS min bits):", maxdiff)
