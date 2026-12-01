# Erdős #902 (Schütte): Cayley tournaments with property S_4 below 67 vertices

## Problem
A tournament has property S_k if every k-set of vertices is dominated by some vertex outside it. f(k) is the least order of an S_k tournament. Known values: f(1), f(2), f(3) = 3, 7, 19. For f(4) the current window is 52 ≤ f(4) ≤ 67:
- The lower bound 52 is Mukunda (Nov 2026), audited but not refereed. The published lower bound is 48 (Reid–McRae–Hedetniemi–Hedetniemi 2004).
- The upper bound 67 is the Paley tournament QR_67.

See `STATUS_CHECK.md` for the literature.

## Results
Throughout, the *Cayley tournament* T(G, D) is defined as follows:
- G is a group and D ⊂ G \ {e} contains exactly one element of each pair {g, g⁻¹}. Such a D exists only if |G| is odd.
- The arcs are x → y iff x⁻¹y ∈ D.

Every Cayley tournament is vertex-transitive.

**Theorem A (computer-verified).** Let G be any group of odd order n with 47 ≤ n ≤ 65. No Cayley tournament T(G, D) has property S_4. The groups are all groups of these orders, 16 in total:
- Z_n for n = 47, 49, …, 65.
- Z_7×Z_7.
- Z_11⋊Z_5 and Z_19⋊Z_3.
- Z_3×Z_21, Z_7⋊Z_9 and Z_3×(Z_7⋊Z_3).

Each of the 2^((n−1)/2) connection sets was checked; there are about 1.9·10^10 (group, D) pairs in total.

Combined with Wilder's cyclic runs (n ≤ 45) and the Szekeres bound f(4) ≥ 47:

**Corollary.** QR_67 is a smallest S_4 tournament among all Cayley tournaments. In particular it is the smallest circulant (rotational) S_4 tournament.

**Theorem B (computer-verified).** Among the 2^33 circulant tournaments on Z_67, exactly two have S_4: D = QR and D = −QR. They are isomorphic via x ↦ −x. So QR_67 is the unique S_4 circulant tournament on 67 vertices up to isomorphism.

**Remark (trivial extension to even orders).** Suppose a tournament on n + 1 vertices has a group acting regularly on n of the vertices and fixing the last vertex ∞. Then ∞ beats all the other vertices or loses to all of them. In the first case {∞, ·, ·, ·} has no dominator. In the second case the other n vertices form an S_4 Cayley tournament. So by Theorem A there is no such S_4 tournament for n + 1 ≤ 66.

### What is new
- **Confirms an earlier claim.** The cyclic part of Theorem A was claimed, without published data, by D. Fisher (private communication 1996, reported in Reid et al. 2004: "the smallest rotational tournament with domination number 5 is QRT67"). J. Wilder (GitHub, 2026) gave certified cyclic runs for n ≤ 45 and both groups of order 49. Our certified sweep of n = 47…65 is an independent, reproducible confirmation of Fisher's claim, not a new theorem.
- **New, as far as we can find:**
  - the non-cyclic groups of orders 55, 57 and 63, so the statement covers *all Cayley* tournaments and not only circulants;
  - the uniqueness statement of Theorem B.
- **No new upper or lower bound on f(4).**

## Method
`src/cayley_sweep.c`:
- For a group given by its multiplication table, it enumerates all 2^m orientation vectors (m = (n−1)/2) in Gray-code order. It keeps the in-neighbourhood bitsets In[x] = x·D⁻¹ (128-bit) up to date incrementally.
- By left translation it suffices to check 4-sets {e, a, b, c}. The set is dominated iff D⁻¹ ∩ In[a] ∩ In[b] ∩ In[c] ≠ ∅; a vertex never dominates itself, so a dominator is automatically outside the set.
- Each D is first tested against a cache of "killer" triples. On a cache miss it runs a full check over all triples, and either a new killer is recorded (`KILLER a b c`) or D is reported as `FOUND`.
- For n = 47…65 there were 0 FOUND. Killer lists hold between 451 and 2852 triples per group.

**Certificate.** For each group, `certs/killers_<G>.txt` is a list K of triples. The claim to verify is: for every orientation s ∈ {0,1}^m some {e, a, b, c} with (a, b, c) ∈ K is undominated in T(G, D_s). This implies Theorem A, because S_4 requires every 4-set to be dominated.

**Independent checker.** `src/check_killers.c` is a separate program with a different formulation:
- It re-verifies the group axioms (identity, associativity, inverses, no involutions).
- For each killer it turns "y dominates {e, a, b, c}" into a conjunction of 4 literals on s, stored as a (mask, value) pair. It drops y in X and contradictory conjunctions.
- It checks all 2^m vectors s in plain counting order, using no bitset adjacency and no Gray code.

All 16 groups give `OK all 2^m orientations killed`; see `logs/checks_summary.txt` and `logs/check_<G>.log`.

**Controls.**
- Positive control for the sweep: the block containing the Paley orientation on Z_67 reports FOUND (`logs/poscontrol_paley67.log`). The full Z_67 sweep finds exactly QR and −QR (`logs/sweep_Z67.log`). Both are re-verified by the brute-force checker `src/check_tournament.py` over all C(67,4) 4-sets (`certs/z67_found_*.json`).
- Negative controls for the checker: a truncated killer list for Z_53 is rejected (`NOT KILLED`), and on Z_67 the checker flags the Paley orientation as not killed.

**Compute.** Two threads. The sweep took 1350 s in total: about 12 min for n ≤ 65 (Z_65 alone 228 s) plus 611 s for Z_67. The independent check took 2440 s (about 41 min).

**Reproduce.**
```
python3 src/groups.py groups
cc -O3 -o src/cayley_sweep src/cayley_sweep.c
cc -O3 -o src/check_killers src/check_killers.c
src/run_sweep.sh Z47 ... Z65          # logs/sweep_<G>.log
src/run_checks.sh                     # logs/check_<G>.log, logs/checks_summary.txt
```
SHA-256 hashes: `certs/SHA256_groups.txt` and `certs/SHA256_certs.txt`.

## Attempts that did not produce results
- **Multicirculant (Z_m-invariant, k orbits plus a fixed point) CEGAR SAT** (`src/cegar_multicirc.py`, CaDiCaL 1.9.5 via python-sat).
  - The exact method works on small cases. It reproduces f(2) = 7 and f(3) = 19 for circulants, gives UNSAT for circulant S_3 on 17, and gives UNSAT for S_3 on 3 orbits of Z_5.
  - It does not scale to the 60–200-variable structured spaces at N ≈ 54–67:
    - Positive controls: QR_67 lies both in the (k=2, m=33, +1 fixed point) family, as orbits of the squares under multiplication, and in the (k=6, m=11, +1) family. CEGAR found neither in 40 min and 25 min respectively; the SAT calls stalled after about 20–30 iterations.
    - The run (k=2, m=27) on N = 54 stalled at iteration 5 and was stopped.
    - No exact multicirculant result is claimed. Logs: `logs/cegar_*`.
- **Simulated annealing.**
  - General tournaments (`src/sa_general.c`): starting from QR_67 minus a vertex (330 undominated 4-sets), no improving moves were found at the temperatures tried.
  - Structured Z_11-invariant space containing QR_67 (`src/sa_struct.c`, 201 variables): SA reached at best 652 undominated 4-sets. It **fails the positive control**, so heuristic search here gives no evidence either way, and we report no heuristic negative results.
- **Lower bound.** Not attempted beyond the literature. The state of the art (52) is a long hand argument posted 4 days before this attempt.

## Caveats
- Theorem A concerns *Cayley* tournaments. A vertex-transitive tournament need not be Cayley. We did not classify non-Cayley vertex-transitive tournaments of orders 55, 57 and 63, so we do not claim "vertex-transitive".
- The certificates are checked by two programs we wrote (same author and session), not by a formally verified checker. There is no Lean proof: a 2^32-case enumeration is far beyond kernel `decide`, and nothing was found that would need a Lean construction proof.
- These are statements about restricted families. f(4) itself remains open in [52, 67].


**Audit note (2026-11-29):** both theorems were independently CONFIRMED (audit/AUDIT.md). The Z_67 uniqueness may already be implicit in Fisher's 1996 claim as quoted by Reid et al. 2004, so read "new" there as "certified/made explicit". The non-cyclic orders 55, 57 and 63 appear new.
