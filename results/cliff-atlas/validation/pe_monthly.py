"""Check: PolicyEngine SNAP for Jan 2026 (FY2026 params) vs our monthly SNAP; and PTC with
Form-8962-style truncation of FPL% to a whole percent."""
import sys, json, math
sys.path.insert(0, './lean-frontiers/cliff-atlas')
sys.path.insert(0, './lean-frontiers/cliff-atlas/validation')
import model as M
from pe_validate import situation, POINTS
from policyengine_us import Simulation
F = M.F
def ptc_trunc(n, e, bench):
    x = F(math.floor(F(e) * 100 / M.fpl25(n)), 100)
    if x < 1 or x > 4: return F(0)
    return max(F(0), bench - M.app_pct(x) * e)
res = json.load(open('./lean-frontiers/cliff-atlas/validation/pe_results.json'))
for (st, hh, e), r in zip(POINTS, res):
    sim = Simulation(situation=situation(st, hh, e))
    jan = float(sim.calculate('snap', '2026-01').sum())
    dec = float(sim.calculate('snap', '2026-12').sum())
    (status,), adults, kids, married = M.HH[hh]; n = len(adults) + len(kids)
    ours = float(M.snap_month(st, n, F(e)))
    s = r['pe']['slcsp']
    pt = float(ptc_trunc(n, e, F(s).limit_denominator(100))) if s else 0.0
    print(f"{st} {hh} {e}: SNAP jan PE {jan:.2f} ours {ours:.2f} | dec PE {dec:.2f} | PTC PE {r['pe']['aca_ptc']:.2f} ours-linear {r['ours'].get('aca_ptc_at_pe_slcsp',0):.2f} ours-trunc {pt:.2f}")
