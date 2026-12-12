"""(1) Lean's Table 2 vs the BIS Table 2 transcription; (2) probability that a random
DV01-neutral single-curve book gets zero GIRR delta capital in ALL three scenarios
(the SBM takes the max over scenarios, MAR21.7)."""
import re, sys, numpy as np
sys.path.insert(0, __file__.rsplit('/',1)[0])
from frtb_matrices import *
txt = open(__file__.rsplit('/',2)[0] + '/data/frtb_params.md').read()
blk = txt.split('GIRR_Table2_BIS:')[1].split('```')[0]
B = np.array([[float(v) for v in re.findall(r'[\d.]+', l)] for l in blk.strip().split('\n') if '[' in l])/100
lean = open('lean/Formal/PSDAudit/GIRR.lean').read()
L = lean.split('def table2 : List (List ℚ) := ')[1].split('\n\n')[0]
rows = re.findall(r'\[([^\[\]]+)\]', L)
from fractions import Fraction as F
LT = np.array([[float(F(v.strip())) for v in r.split(',')] for r in rows])
print('Lean Table 2 == BIS transcription:', np.array_equal(np.round(LT,4), np.round(B,4)), LT.shape)
R = girr_rho(); RW = np.array([0.017,0.017,0.016,0.013,0.012,0.011,0.011,0.011,0.011,0.011])
rng = np.random.default_rng(7); n = 100000; allz = 0; anyz = 0
Ss = {s: scen(R, s) for s in ['medium','high','low']}
for _ in range(n):
    d = rng.normal(size=10); d -= d.mean(); x = d*RW
    neg = [x@Ss[s]@x < 0 for s in Ss]; allz += all(neg); anyz += any(neg)
print(f'random DV01-neutral books: zero in all three scenarios {allz/n:.2%}; zero in at least one {anyz/n:.2%}')
