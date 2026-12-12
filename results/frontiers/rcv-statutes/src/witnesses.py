"""Fixed witness profiles (found by search.py / utah.py / stv_search.py) re-checked and
printed with traces. Output: ../out/witnesses.txt and ../out/witnesses.json"""
import json
from rcv import winners, trace, show_ballot, tie_free
from readings import READINGS, X
from utah import utah_multi
from stv import stv
NM = 'ABCDEFGHX'
A,B,C,D,E = 0,1,2,3,4
def s(*cs): return tuple((c,) for c in cs)
W = {
 'ME_overvote_rule_vs_statute': ((4, s(E)), (3, s(D)), (2, ((A,), (B, C), (D,))), (1, s(B))),
 'AK_stop_vs_truncate':         ((4, s(E)), (3, s(D)), (2, ((A,), (B, C), (D,))), (1, s(B))),
 'HI_ME_revival':               ((3, s(A)), (2, s(B)), (2, ((C, D), (B,))), (1, s(C))),
 'ME_overvote_count':           ((4, s(D)), (3, s(B)), (2, ((A,), (B, C), (D,)))),
 'ME_2A_vs_D':                  ((2, s(A)), (2, ((X,), (), (), (B,))), (1, s(B))),
 'MPLS_repeat':                 ((2, s(B, B, C)), (1, s(A))),
 'MPLS_vs_rctab_cfg':           ((2, s(A)), (2, ((A, C), (B,))), (1, s(B))),
 'NYC_batch_P_vs_L':            ((2, s(D, C, E)), (3, s(E, C, A)), (1, s(B, A)), (2, s(A, D))),
 'HI_batch_P_vs_none':          ((2, s(D, C, E)), (3, s(E, C, A)), (1, s(B, A)), (2, s(A, D))),
 'MPLS_batch_P_vs_L':           ((1, s(A, D)), (1, s(D, C, E)), (2, s(E, A, D)), (2, s(C, E, B)), (3, s(A, C))),
 'NYC_batch_le_vs_rctab':       ((1, s(A, C)), (2, s(B, E)), (2, s(E, B, C)), (1, s(C, B, A))),
 'STOP_batch_strict':           ((2, ((A,), (B, C), (E,))), (3, s(B)), (7, s(D)), (6, s(E))),
 'RCTAB_batch_multicont':       ((2, ((A,), (B, E), (D,))), (3, s(E)), (6, s(B)), (7, s(D))),
 'HI_batch_L_le_vs_none':       ((2, s(D, B, C)), (1, s(B, D, C)), (1, s(C, B, D))),
}
UTAH = ((2, s(B, A)), (2, s(C, A, B)), (1, s(A, C)))
UTAH_DEN = ((4, s(A)), (3, s(B)), (2, s(C)))
STV1 = ((4, s(D, E, C)), (1, s(C, E, B)), (2, s(A, D, B)), (3, s(E, A, D)), (1, s(C, D, E)))
STV2 = ((2, s(E, C, D)), (3, s(C, E, B)))
def names(ws): return sorted(NM[c] if isinstance(c, int) else c for c in ws)
out = []; js = {}
for k, prof in W.items():
    e = READINGS[k]; cands = list(range(e['n']))
    w1 = winners(prof, cands, e['R1']); w2 = winners(prof, cands, e['R2'])
    out.append(f"== {k}: {e['juris']}  (candidates {''.join(NM[c] for c in cands)}, {sum(n for n,_ in prof)} ballots)")
    out += [f"   {n} x {show_ballot(b, NM)}" for n, b in prof]
    for lab, r, w in ((e['L1'], e['R1'], w1), (e['L2'], e['R2'], w2)):
        out.append(f"   [{lab}] winners={names(w)} tie_free={tie_free(prof, cands, r)}")
        out += ["      " + l for l in trace(prof, cands, r, NM)]
    js[k] = dict(juris=e['juris'], profile=[[n, [list(rk) for rk in b]] for n, b in prof],
                 R1=e['L1'], W1=names(w1), R2=e['L2'], W2=names(w2))
a = utah_multi(UTAH, range(4), 2, 'restart'); b = utah_multi(UTAH, range(4), 2, 'continue')
out.append("== UT_multi_restart_vs_continue: Utah 20A-4-603(7)-(8), 2 seats, candidates ABCD")
out += [f"   {n} x {show_ballot(x, NM)}" for n, x in UTAH]
out.append(f"   [restart (fresh IRV among non-elected)] {[names(z) for z in a]}")
out.append(f"   [continue (excluded stay excluded)]   {[names(z) for z in b]}")
js['UT_multi'] = dict(W1=[names(z) for z in a], W2=[names(z) for z in b])
a = utah_multi(UTAH_DEN, range(3), 1, 'restart', 'continuing'); b = utah_multi(UTAH_DEN, range(3), 1, 'restart', 'all')
out.append("== UT_denominator: Utah 20A-4-603(1)-(2) 'more than 50% of the valid rankings counted'")
out += [f"   {n} x {show_ballot(x, NM)}" for n, x in UTAH_DEN]
out.append(f"   [continuing rankings] {[names(z) for z in a]}   [all rankings counted] {[names(z) for z in b]}")
js['UT_den'] = dict(W1=[names(z) for z in a], W2=[names(z) for z in b])
for key, prof, n, S in (('MPLS_STV_one_vs_simul', STV1, 5, 3), ('MPLS_STV_batch_underfill', STV2, 5, 3)):
    out.append(f"== {key}: Minneapolis 167.70 vs simultaneous (Portland 2.08.030(C) / RCTab multiWinnerAllowMultipleWinnersPerRound), {S} seats")
    out += [f"   {m} x {show_ballot(x, NM)}" for m, x in prof]
    res = {}
    for m in ('mpls', 'one', 'simul'):
        for ex in (False, True):
            res[f"{m}{'_exact' if ex else ''}"] = [names(z) for z in stv(prof, range(n), S, m, exact=ex)]
    for k2, v in res.items():
        out.append(f"   [{k2}] {v}")
    js[key] = res
open('../out/witnesses.txt', 'w').write("\n".join(out) + "\n")
json.dump(js, open('../out/witnesses.json', 'w'), indent=1)
print("\n".join(out))
