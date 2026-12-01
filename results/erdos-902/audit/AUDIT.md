# Adversarial audit: Erdős #902, Cayley S_4 tournaments (Theorem A, Theorem B)

Auditor: an independent agent, 2026-11-29. Everything in `audit/` was written before `src/` was read. The one exception is a soundness read of `src/check_killers.c`, done after my own code existed.

## Verdicts

| Claim | Verdict |
|---|---|
| Definitions (S_k, Cayley tournament) | CONFIRMED |
| Group list (16 groups) complete and tables correct | CONFIRMED |
| Theorem A: no Cayley S_4 tournament for odd orders 47–65 | CONFIRMED by an independent search with a different algorithm |
| Theorem B: exactly ±QR among the 2^33 circulants on Z_67 | CONFIRMED by an independent search |
| Corollary and even-order Remark | CONFIRMED (one minor note below) |
| Novelty claims | CAVEATS (Theorem B's novelty is weaker than stated) |

## 1. Definitions

**S_k.** The definition is "every k-set is dominated by some vertex outside it, which beats all k". It matches:
- erdosproblems.com/902 (curled): "every set of n vertices is dominated by at least one other vertex".
- Reid–McRae–Hedetniemi–Hedetniemi, AJC 29 (2004) 157–172, §3, read from the PDF: "a vertex u which dominates all vertices in S"; S_k ⇔ γ(T) > k.

Javier–Llano–Zuazua (CDM 21 (2026?) 73–90) use the reverse orientation: x is dominated by all of A. Reversing every arc swaps the two conventions. That does not change f(k), and it does not change the Cayley statements, because reversing T(G,D) gives T(G,D⁻¹), which is in the same enumerated family.

**Cayley tournament.** The definition is D ∩ D⁻¹ = ∅ and D ∪ D⁻¹ = G∖{e}, with x→y iff x⁻¹y ∈ D. This is a tournament exactly when G has no involution, that is, when |G| is odd.
- Left translations are automorphisms: (gx)⁻¹(gy) = x⁻¹y.
- So every 4-set X maps to a 4-set containing e (translate by x⁻¹ for some x ∈ X), and dominators are carried along. Restricting the check to 4-sets {e,a,b,c} is lossless.
- Reid's "rotational tournament" is exactly the case G = Z_n.

## 2. Group list

Number of groups of each odd order in 47..65 (standard SmallGroups counts):

| Order | 47 | 49 | 51 | 53 | 55 | 57 | 59 | 61 | 63 | 65 |
|---|---|---|---|---|---|---|---|---|---|---|
| Groups | 1 | 2 | 1 | 1 | 2 | 2 | 1 | 1 | 4 | 1 |

That is 16 groups in total.
- 51 = 3·17 and 65 = 5·13 give only cyclic groups, since 3 ∤ 16 and 5 ∤ 12.
- 55 has C11⋊C5 (5 | 10). 57 has C19⋊C3 (3 | 18).
- 63 has C63, C3×C21, C7⋊C9 and C3×(C7⋊C3).

`audit/groupcheck.py` checks every `.tbl` file:
- full associativity, Latin square, identity and inverses;
- invariants: abelian or not, centre size, exponent, element-order histogram.

All 17 tables, including Z67, are groups. The invariants separate the 16 order types and match the labels:
- Z7xZ7 has exponent 7.
- Z11sdZ5 and Z19sdZ3 are non-abelian with trivial centre.
- Z3xZ21 is abelian with exponent 21.
- Z7sdZ9 is non-abelian, has 42 elements of order 9 and |Z| = 3.
- Z3x(Z7sdZ3) is non-abelian with exponent 21 and |Z| = 3.

The list is complete and correct.

## 3. Independent re-derivation

`audit/dfs_s4.c` (and `dfs_s4_fix.c`) uses a different algorithm from the authors' Gray-code sweep and killer cache.
- It runs a depth-first search over the orientations of the inverse pairs.
- It keeps, for every vertex x, a superset Poss[x] of the vertices that could still beat x in some completion.
- A branch is pruned when Poss[e]∧Poss[a]∧Poss[b]∧Poss[c] = ∅ for some 4-set {e,a,b,c}. This pruning is sound.
- At a leaf, Poss is exact, so the surviving leaves are exactly the S_4 Cayley tournaments.
- It uses no certificates and no killer lists.

Controls:
- Cyclic S_2 on Z7 gives exactly ±QR7.
- Circulant S_3 on Z17 and Z21: none. On Z19: exactly ±QR19.

Results (`audit/logs/summary.txt`, `audit/logs/dfs_*.log`):
- **All 16 groups of orders 47–65: found = 0.**
- The 5 abelian groups of orders 59–65 were run with rep[0] ∈ D fixed. This is valid WLOG because x ↦ −x is an isomorphism T(G,D) ≅ T(G,−D) when G is abelian.
- The non-abelian groups were run with no symmetry reduction.

Theorem B:
- On Z67 with 1 ∈ D fixed (again WLOG by D ↦ −D), the search found exactly one S_4 connection set, and it equals QR67.
- So the full space contains exactly QR and −QR, which agrees with Theorem B.
- `audit/bruteqr.py` confirms by brute force that QR67 has no undominated 4-set.
- Runtime: about 72 min.

The authors' certificates were also checked by `audit/certcheck.c`. It is a naive checker that enumerates all 2^m orientations, builds D explicitly and tests each killer {e,a,b,c} against every y by direct table lookups.
- Z7xZ7: OK, 0 orientations unkilled.
- Z11sdZ5: OK, 0 orientations unkilled.
- Negative control (the first 60 killers of Z53): rejected: FAIL, with 6,787,049 of the 2^26 orientations unkilled (see `audit/logs/negctl_Z53.txt`).

Read of `src/check_killers.c`:
- It enumerates all 2^m vectors, including m = 32 via a uint64 loop.
- It builds one (mask, value) conjunction per candidate y ∉ X and correctly drops contradictory conjunctions.
- It validates the killer triples.
- No soundness bug was found.

Wilder's receipts (`jaredwilder/erdos902`, `tools/receipt-k4-n47/49/65.json`) are TIME_LIMIT, not UNSAT. That is consistent with the write-up's description.

## 4. Corollary and Remark

**Corollary.** "QR67 is a smallest S_4 Cayley tournament" holds.
- It already follows from Theorem A together with the general bound f(4) ≥ 47 (Szekeres; ≥ 48 published). Wilder's cyclic runs for n ≤ 45 are not needed, since the general bound covers every tournament below 47.
- Minor: the write-up cites both, which slightly overstates the dependence on Wilder's runs. Harmless.

**Remark (even orders).** The argument is correct:
- The fixed point ∞ is joined uniformly to the single regular orbit.
- If ∞ beats everything, every 4-set containing ∞ is undominated.
- Otherwise ∞ dominates nothing, so the orbit must itself be an S_4 Cayley tournament.

## 5. Novelty

Searched:
- erdosproblems.com/902 (4 comments, no proof claims);
- Reid et al. 2004 (PDF);
- Jeffries arXiv:2604.08790;
- Javier–Llano–Zuazua (CDM);
- the Wilder repos: `erdos902` (CYCLIC_SKEW_CEGAR.md, ORDER49-CAYLEY-ELIMINATIONS.md, receipts), `erdos902-tournament-f4`, and the repo list;
- the Mukunda repo and paper tex (grep for Cayley, circulant, rotational, unique, 67: nothing relevant);
- GitHub repo search and web searches.

Findings:
- **Cyclic orders 47–65.** Already claimed by Fisher (1996, unpublished, reported in Reid et al. 2004: "the smallest rotational tournament with domination number 5 is QRT67"). This is a confirmation, not new, and the write-up says so correctly.
- **Order 49, both groups.** Already done by Wilder with DRAT. The write-up says so.
- **Non-cyclic groups of orders 55, 57, 63.** No prior treatment found. This appears new, but it is a modest computational extension.
- **Theorem B (uniqueness).** CAVEAT. Fisher's sentence "the smallest rotational tournament with domination number 5 *is* QRT67" can be read as already identifying the S_4 rotational tournament on 67 vertices, which would be uniqueness up to isomorphism. No data was published, so a certified exhaustive statement is still a useful contribution. It should be presented as "certifies / makes explicit, possibly implicit in Fisher's 1996 claim" rather than flatly "new".
- **No bound on f(4) changes.** The write-up states this correctly.

## Issues found (none fatal)
1. Theorem B novelty: soften as described in §5.
2. The Corollary needs only the general bound f(4) ≥ 47, not Wilder's runs (cosmetic).
3. Both certificate checkers came from the same author and session. This audit supplies a third, algorithmically different verification, which addresses that concern.
4. The "Cayley, not vertex-transitive" caveat is stated correctly. Non-Cayley vertex-transitive tournaments of orders 55, 57 and 63 remain unchecked.

## Files
- `audit/groupcheck.py`: group axioms and invariants.
- `audit/dfs_s4.c`, `audit/dfs_s4_fix.c`: independent exhaustive search.
- `audit/certcheck.c`: naive certificate checker.
- `audit/bruteqr.py`: QR67 brute-force check.
- `audit/run*.sh`, `audit/logs/`: driver scripts and logs.
