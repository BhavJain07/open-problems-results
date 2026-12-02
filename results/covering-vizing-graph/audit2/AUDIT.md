# Audit 2: round-2 computational results (profile method, ILP, reduction)

**Verdict: CONFIRMED, with minor issues.** None of the issues affects a claimed result.

## 1. Soundness argument, re-derived from scratch
Suppose D dominates G□H, γ_r(G)=k, H is connected with γ_r(H) ≥ m, and |D| ≤ K = mk−1. Pad D to K entries by repetition and sort the entries by a. Let π(h)_i = min(d_H(b_i,h), r+1). Each of the following is a necessary condition:
- **(i) Fibres.** For each g, the centres with d_G(a_i,g) ≤ r project onto an r-dominating set of H. That set has at least γ_r(H) ≥ m distinct vertices, so at least m indices qualify. Repetition only adds indices.
- **(ii) Good.** (g,h) is dominated, so some i has d_G + d_H ≤ r. Then d_H ≤ r, so the capped value equals the true distance.
- **(iii) Closure.** If 1 ≤ p_i ≤ r, the next vertex on a geodesic to b_i has p_i−1 in coordinate i. Every coordinate of its profile changes by at most 1, and capping preserves this. Its profile is also Good, so S lies inside the greatest closed subset of Good. That subset exists because unions of closed sets are closed.
- **(iv) Connectivity.** H is connected, so S lies in a single ∞-norm component.
- **(v) Centres.** p_i = 0 exactly when h = b_i, so there is one profile per coordinate (duplicated centres share it). Symmetry follows from d(b_i,b_j) = d(b_j,b_i).
- **(vi) Non-domination.** Any m−1 or fewer of the b_i fail to dominate H.

γ_r(H) ≥ m enters only through (i) and (vi). Both are relaxations, and that is fine for soundness. The realising graph can have γ=1, as both programs show, but that only weakens the method, never makes it unsound.

**Search procedure.** Taking the gfp, restricting to one component, discarding components without all zeros, caps and (vi)-sets, and branching on z_i with the symmetric deletion all keep any S that is actually realised. "PROVEN" requires full_configs = 0, so a branch whose verification fails still counts as INCONCLUSIVE, not as proven.

**Reading of profile2.c.** It matches the argument: the fibre count, Good, worklist gfp support counts, components, the (vi) check for |I| ≤ M−1, and the branching. Array bounds are fine for K ≤ 9 and NP ≤ 400000.

## 2. Independent implementation (`prof.py`)
This uses a different algorithm: a numpy grid, a naive fixpoint by morphological dilation, `scipy.ndimage.label` with a full 3^K structure, branching on the coordinate with the fewest zeros, and its own BFS and γ.

| sample | result |
|---|---|
| r=2 γ=3 m=2: 10 graphs (idx 0,1,2,4,50,100,200,300,400,456) | all PROVEN, multiset counts equal theirs |
| r=3 γ=3 m=2: idx 0, 7, 119 | all PROVEN, counts equal |
| r=2 γ=2 m=3: idx 2, 3, 14, 50 | all PROVEN, counts equal |
| cycles r=2 γ=3 (C11–C14), r=2 γ=2 m=3 (C6–C9), r=3 γ=3 (C16, C17) | all PROVEN, counts equal |
| γ in files recomputed | all agree |
| cycle files | verified to be C_n with the stated γ |

Node counts differ from theirs, as expected with a different branching order. Every verdict agrees.

**Positive controls.**
- With K = mk (KPLUS=1), both programs return NOT PROVEN on C11 (r=2) and C6 (r=2, m=3).
- **Necessity trace (`trace.py`)** is the stronger check. It used 65 random real pairs (40 with r=2, 25 with r=3), with H having γ ≥ 2 and an optimal cover of G□H found by SAT. For each pair it confirmed that the true profile set S survives every pruning step and every branch along the true z. It also confirmed that S satisfies (i) and (vi). There were 0 failures.

The authors' own binary, rebuilt in `build/`, reproduces r2_k4 idx 2 as PROVEN with 93582 nodes, identical to their file.

## 3. Reduction to edge-maximal graphs
- **Lemma mono is valid.** G* is a maximal supergraph inside {γ_r ≥ γ_r(G)}. Adding edges never increases γ_r, so γ_r(G*) = γ_r(G) exactly, and γ_r(G□H) ≥ γ_r(G*□H) ≥ m·γ_r(G*). The class is closed under edge deletion that preserves connectivity, so generating it from spanning trees is complete.
- **Case analysis checked.** I checked the sub-cases of Thm 4.1 and the derived size bounds 14/17/17 against the table, and checked the cycle ranges in Prop 4.2 (b) and (c). They are covered by profile runs, the packing bound and Lavidal.
- **Independent enumeration (`enum_check.py`)** used networkx trees, edge closure and isomorphism tests. The counts below match the paper's table exactly, and the edge-maximal graphs with ρ<γ match their list files one-to-one up to isomorphism:

| r | k | n | class | edge-maximal | edge-maximal with ρ<γ |
|---|---|---|---|---|---|
| 2 | 3 | 11 | 1010 | 11 | 5 |
| 2 | 3 | 12 | 32326 | 66 | 52 |
| 2 | 4 | 14 | 10010 | 13 | 7 |
| 2 | 2 | 9 | 3216 | 20 | 20 |
| 3 | 3 | 15 | 48113 | 48 | 10 |

## 4. ILP spot check
I re-solved 5 of the 87 r=3 (3,3) pairs exactly with SAT (CaDiCaL plus a sequential-counter cardinality encoding), which is a different method from HiGHS. The γ values of the factors were recomputed.

For pairs (0,123), (12,133), (25,125), (123,138) and (138,138), "≤ 8 centres" is UNSAT and "≤ 9 centres" is SAT. The SAT witness was re-verified directly. So the optimum is 9 = 3·3, matching their result.

## Issues (minor, none invalidates a claim)
1. `profile2.c` says "see profile.c for the argument", but `code/profile.c` does not exist. The argument lives only in the paper.
2. `profile2.c` line 66 sets `comp=lc`, and `lc` is freed later. Afterwards `main` calls `realloc(comp)` on the next graph, which is a use-after-free. This is reachable only after a full configuration (nfull > 0), so it never happens in an all-PROVEN run. It could crash or corrupt multi-graph KPLUS runs.
3. Wording of the control claim: WRITEUP says the KPLUS control "finds and realises genuine covers". On C11, their binary gives INCONCLUSIVE with 55 full configs, all of them eccfail: every realised H has γ_r=1. My first realisations also had γ=1. So realising a cover does not by itself exhibit an H with γ ≥ m. The control does show that the search is not vacuous. The real necessity evidence is the trace test above.
4. Not independently re-run here: the K=7 profile runs with my implementation (too slow in Python on the loaded machine; checked only by rebuilding their binary), the remaining 82 ILP pairs, and the pair-enumeration B&B.

## Files
`prof.py`, `trace.py`, `satdom.py`, `enum_check.py`; outputs `mine_*.txt`, `trace_r{2,3}.txt`, `sat_r3_33_pick5.txt`, `enum_check.txt`, `theirbin_*.txt`.
