# 5R3E: five sages in a row, three symbols, no seat labels

**Source:** Khovanova–Knop, "Sages and Their Anonymous Slips", arXiv 2610.33032, Question 12. The paper proves 3 ≤ r_E(5) ≤ 4.

**Outcome:** NOT SETTLED. Everything points to "no protocol exists", but there is no proof. The Lean work consists of a faithful statement and a kernel-checked positive control. See STATUS.md.

## 1. Exact model (re-derived from Section 2 of the paper)

- **Seating.** The sages 0..4 sit in an unknown row order: one of 120 permutations. Seat 0 is the left end.
- **Local view.** A sage's local view is (name, left neighbour or none, right neighbour or none).
  - An end sage therefore knows which end it is at.
  - There are no seat labels, so an interior sage does not know whether it is in seat 1, 2 or 3.
  - There are 100 local views: per sage, 4 left-end, 4 right-end and 12 interior.
- **Protocol.** A protocol is a function from local views to {0,1,2}. Only the multiset of the five symbols is announced.
- **Success.** For every sage x and every local view v, the 6 = (5−2)! seatings that give x the view v must have pairwise distinct multisets.
  - This is exactly the verification condition in the paper (Proposition 11's proof) and in its supplement verifiers.
- **Encoding.** Write a group for each (x, v) and its 6 rows.
  - The union of all within-group row pairs is 1260 distinct "must-differ" pairs of rows. This set has the same size as the edge set of the 21-regular conflict graph on the 120 rows.
  - Views that two rows share cancel, so each pair becomes a constraint "multiset of 3 or 4 view-values ≠ multiset of 3 or 4 other view-values". There are 240 pairs of size 3 and 1020 of size 4.
  - Direct CNF: one-hot variables X[v][c] (300 variables). Each pair contributes every clause that forbids an equal-multiset assignment, giving 674,500 clauses with no auxiliary variables.

## 2. Validation of the encoding

`scripts/validate_encoding.py` is an independent brute force. It reads the rules directly and does not import `common.py`. It compares "protocol succeeds" with "one-hot assignment satisfies the CNF":

| Case | Protocols tested | Succeeding | CNF agrees |
|---|---|---|---|
| S=3, K=1,2 | all (1 and 262,144) | all | yes |
| S=4, K=1 | all | 0 | yes |
| S=4, K=2 | 20,000 (random, plus mutations of the paper's 4R2E tournament protocol) | 5,311 | yes |
| S=5, K=4 | 60 (mutations of the paper's 5R4E table) | 5 | yes |
| S=5, K=3 | 150 random | 0 | yes |

The solver controls also behave as expected:

- **Satisfiable instantly:** 4R2E, 5R4E. The paper says both are solvable; the 5R4E solution kissat found is also confirmed by `scripts/verify_strategy.py`.
- **Refuted instantly:** 4R1E and 5R2E. The paper says both are impossible.
- **Paper's own tables:** the paper's 5R4E table passes `verify_strategy.py`, and it also passes the Lean kernel check (§5).

## 3. Attack and results

All runs used at most 3 threads.

1. **Monolithic SAT.** No answer from any of these runs:
   - triage kissat run: 60 min (`/tmp/fresh_probe/s53_long.out` is empty, so it timed out);
   - auxiliary-variable encoding with lex-leader: kissat 47 min, cadical 3 min (then stopped);
   - direct encoding plus full lex-leader symmetry breaking, kissat: 43 min, then a second run of 3 h wall-clock (about 2.7 CPU-h) with no answer;
   - the same, cadical: 2.5 h wall-clock (about 2 CPU-h) with no answer.
   - **Symmetry breaking.** The lex-leader breaking is for the full group S5 (names) × Z2 (row reversal) × S3 (symbols), of order 1440. That gives 430,859 variables and 1,963,299 clauses. It is complete: exactly one assignment per orbit survives.
   - **Symmetry check.** `scripts/check_symmetry.py` verifies that all 240 name/reversal maps preserve the 1260 pair constraints. It also spot-checks 5 random group elements clause by clause on the whole CNF.
2. **Sub-instances.**
   - **Easy subsets.** Only end sages decoding: satisfiable at once. Interior sages of 4 named sages: satisfiable.
   - **Interior views only** (780 pairs): no answer after 300 s plain, nor after 2 h with lex-leader.
   - **Only sages 0, 1, 2 decoding** (828 pairs): no answer after about 50 min.
   - **CEGAR group growth.** Starting from no groups, add the group most violated by kissat's current model:
     - satisfiable up to 50 of the 100 groups;
     - the 51-group instance timed out (900 s).
   - **Local-search core.** A greedy local-search core of 39 groups is actually satisfiable: kissat solves it in 0.7 s.
3. **Protocols with extra symmetry.** For every conjugacy class of cyclic subgroups ⟨g⟩, g = (name permutation, reversal or not, symbol permutation), I imposed f(g·v) = τ(f(v)).
   - 35 of the 41 classes are UNSAT within 60 s.
   - These were open after 60 s, then decided or not as follows:
     - (12)(rev)(ab) and (12)(34)(rev)(ab): UNSAT;
     - (12)(34) with symbol action id or (ab): open after 15 min;
     - pure reversal with symbol action (ab): open after 15 min;
     - pure reversal-invariant protocols: open after 15 min, then a further 75 min run with no answer.
   - So no protocol with a symmetry of order 3, 4, 5 or 6 exists, and none fixed by a single transposition of names. These are UNSAT results without certificates (§4).
4. **Heuristic evidence for NO.**
   - Simulated annealing over all 3^100 tables never got below **21 violated row pairs** in 8 runs (17M–50M moves each). The same code solves 5R4E in 0.3 s.
   - A first-moment count also points to NO. Treating the 1260 pair constraints as independent, the expected number of solutions is about 3^100 · (1−0.0974)^1020 · (1−0.1276)^240 ≈ e^−27.
   - Caution: sub-instances where this count is large (interior-only, ≈ e^28) are still hard for local search, so the instance is strongly structured, not random-like.
5. **Plain search estimates.** A depth-first search with a greedy view order and pair checks needs 2.17·10^7 nodes for 5R2E, which matches its Knuth estimate. For 5R3E the Knuth estimate is about 7·10^20 nodes. So a Lean-kernel case split without CDCL-style learning is out of reach.

## 3b. Round 2 (2026-12-01): cube-and-conquer feasibility, and a proof-producing portfolio

- **Regeneration.** `d53.cnf` and `dlex53.cnf` were regenerated, and their hashes match `work/HASHES.sha256`.
- **Lex-leader check.** `scripts/check_lexleader.py` takes random protocols, including highly symmetric ones, and maps each to the lex-maximal element of its orbit. In every trial, that element together with the prefix-equality chain values satisfies all symmetry-breaking clauses. Together with `check_symmetry.py`, this supports the claim that d53 is SAT ⇔ dlex53 is SAT.
- **Cuber.** Building march_cu from a downloaded copy was refused by the environment's permission check, so I wrote my own: `scripts/cuber.c`. It is a lookahead cuber that runs clause-level unit propagation on dlex53 and branches ternarily on views.
- **Cube counts.** Knuth estimates of the number of live cubes, where "fixed" means the number of views fixed:

  | Views fixed | Estimated live cubes |
  |---|---|
  | 15 | 1.2·10^5 |
  | 20 | 2.5·10^7 |
  | 25 | 4.6·10^9 |
  | 30 | 9.9·10^11 |

  The tree grows by about ×2.9 per view, so unit propagation prunes almost nothing. Constraints compare multisets of 3–4 values and only fire once nearly everything is assigned.
- **Cube hardness.** I timed kissat on sample cubes:
  - 12 or 20 fixed views: 5 of 6 time out at 300 s and 200 s respectively.
  - 25 fixed views: all 6 time out at 200 s.
  - 30 fixed views: 49–129 s each.

  Total cube-and-conquer work is therefore about 10^13 to 10^14 CPU-seconds, so it is **infeasible**.
- **Portfolio.** I then ran a 6-thread portfolio on dlex53, all with 7.5–8 h limits:
  - cadical with seeds 1–3, each streaming binary LRAT through a FIFO into cake_lpr, so no proof is stored and any UNSAT is checked as it is produced;
  - kissat with the default and `--unsat` configurations;
  - kissat on the reversal-invariant subclass.

  I tested the streaming pipeline on 5R2E (VERIFIED UNSAT). I also confirmed that cake_lpr rejects a corrupted proof.
- **Result: every run hit its time limit with no answer** (exit 124 at 2026-12-02 04:00–04:42). That is about 45 CPU-hours in total.
  - cake_lpr reported "failed to parse line" at lines 17–18 million. This is just the LRAT stream being cut off mid-line when the solver was killed; it does not point to a bad proof.
  - The reversal-invariant subclass also stayed open after 7.5 h.

## 4. What would be needed to finish

- **If the answer is NO** (expected): a CDCL refutation of `dlex53.cnf`, or of `d53.cnf` plus a verified symmetry-breaking argument. These CNFs were deleted to save space; their hashes are in `work/HASHES.sha256`. Regenerate them with `cd scripts; python3 gendirect.py 5 3 ../work/d53.cnf; python3 symbreak.py ../work/d53.cnf ../work/dlex53.cnf 5 3`. It should come with an LRAT proof checked by cake_lpr.
  - Expected effort: many CPU-hours to days. Good routes are cube-and-conquer with a lookahead cuber (march_cu is not installed here), or a multi-core cluster.
  - A Lean-native proof would then need an LRAT checker evaluated in the kernel. The proof size makes that unrealistic, so the honest end state would be "SAT-certified, with the Lean statement and the encoding bridge formalised".
- **If the answer is YES:** `succeeds_of_check` in `Check.lean` already turns any table into a Lean proof of `Solvable 3` by `decide +kernel`, in about 30 s of kernel time. It has been tested on the paper's 5R4E table.

## 5. Lean

Files are in `formal/Formal/FiveSages/`. They use only standard axioms and no `native_decide`.

- **`Defs.lean`** is the faithful statement.
  - `Seating := Equiv.Perm (Fin 5)` and `View := Fin 5 × Option (Fin 5) × Option (Fin 5)`.
  - `viewOf` gives a sage's local view, and `slips p σ : Multiset (Fin n)` is the announcement.
  - `Succeeds p := ∀ x σ τ, viewOf σ x = viewOf τ x → slips p σ = slips p τ → σ = τ`, and `Solvable n := ∃ p, Succeeds p`.
  - Question 12 is `Solvable 3`.
- **`Check.lean`** gives a list-based Boolean check and proves `succeeds_of_check : checkProtocol p = true → Succeeds p`.
  - The check uses Nodup over the 600 digests of (seating, seat), built with `List.permutations'`.
  - The proof bridges `Equiv.Perm` to lists with `Equiv.Perm.ofFn_comp_perm`.
- **`Control4.lean`** is the positive control. It proves `solvable_four : Solvable 4` from the paper's 5R4E table by `decide +kernel`, which takes about 2.5 min to compile. This shows the formal definition is non-vacuous and agrees with the paper on a known case.

## 6. Files

- `STATUS_CHECK.md`: the novelty check.
- `scripts/`:
  - model: `common.py`;
  - encoders: `gendirect.py`, `pairs2cnf.py`, `symbreak.py`;
  - checks: `validate_encoding.py`, `check_symmetry.py`, `verify_strategy.py`;
  - searches: `ls.c`, `lsp.c`, `core.c`, `cegar.py`, `invariant.py`, `dfs.c`, `knuth.c`;
  - Lean table generator: `lean_table.py`.
- `work/`:
  - `pairs5.txt` and `groups5.txt`: the 1260 constraints;
  - `core1.log` and `cegar.log`: subset experiments;
  - `inv2.log`: the invariant classes;
  - `validate.log`.
- `dl/`: the paper source and supplement, plus the lefttosolve2 proof file. The AFTD kb was deleted after the check; its hash is in STATUS_CHECK.md.
- `tools/`: kissat 4.0.4, cadical 3.1.0, drat-trim, cake_lpr. Copied from erdos-580; not used for a proof, since no UNSAT was obtained.
