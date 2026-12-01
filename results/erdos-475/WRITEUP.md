# Erdős #475 (Graham's rearrangement conjecture): verification for all primes p ≤ 41

## Problem
erdosproblems.com/475 (checked 2026-11-29; "decidable"; last edited 5 Mar 2026). Let p be prime. Can every
A ⊆ 𝔽_p \ {0}, |A| = t, be ordered a_1, …, a_t so that the partial sums a_1 + ⋯ + a_m (1 ≤ m ≤ t) are
pairwise distinct? Such an ordering is a *valid ordering*. The *strong* (Alspach / "sequencing") form also
asks that the proper partial sums be nonzero. No formal-conjectures file exists for #475.

## Status of the literature (Step 1)
- t = p−1: Graham (1971). p−3 ≤ t ≤ p−1: Hicks–Ollis–Schmitt (HOS19).
- t ≤ 12 in Z_p: Costa–Della Fiore–Ollis–Rovner-Frydman (EJC 2022), called [CoPe20] on the site.
- **t ≤ 20 in every abelian group** (strong form): Costa–Della Fiore–Fontana–Vena, arXiv:2603.20961 (Mar 2026).
  The same paper notes that cyclic groups of order ≤ 25 were settled computationally by
  Costa–Morini–Pasotti–Pellegrini (Discrete Math. 2018). So p ≤ 23 is covered by published work.
- **All sufficiently large p**: Kravitz 2024; Bedert–Kravitz (arXiv:2409.07403); Costa–Della Fiore
  (arXiv:2602.19989; t ≤ e^{c(log p)^{1/3}}); Pham–Sauermann (arXiv:2602.15797); BBKMM (arXiv:2508.18254);
  Müyesser–Pokrovskiy. Together these give p ≥ p0, with p0 **ineffective / unstated**.
- Later: Kuang–Wang (arXiv:2610.34424) prove it for |S| ≥ n0 in every finite abelian group, and
  Nguyen–Tran–Vu (arXiv:2610.40712, 29 Oct 2026) do the same. NTV's abstract says "in its full
  generality", but their Theorem 1.5 only covers |S| ≥ C for an absolute, ineffective constant C. **No
  source settles all primes.** The finite remainder (small p, mid-range t) stays open. The forum is
  suspended, with 3 comments, all about the asymptotic papers.
- **Computational frontier (not refereed):** Jared Wilder's GitHub repositories (Sep 2026).
  - `graham-alspach-certificates` / `-sequenceability` give full per-orbit certificates for Z_29 (t=21–28)
    and Z_31 (t=21–30).
  - `graham-alspach-extended` gives certificates for Z_37 t=29–36, Z_41 t=34–40, Z_43 t=36–42, Z_61 t=56–60.
  - `graham-alspach-z53-z71` *claims* Z_37 t=21–36 and Z_41 t=21–40 complete (2.0·10¹⁰ orbit representatives),
    plus partial results for Z_43, Z_47, Z_53, Z_71. Only 1,345 witnesses are stored for these, so the
    middle-range claims for p = 37 and 41 have **no public certificate**.
  - Combined with arXiv:2603.20961, this would settle p ≤ 41. It is unrefereed and only partly certified.

Hence the problem is **not** "already solved elsewhere". Our contribution is an independent,
reproducible re-verification of the p ≤ 41 frontier, with certificates where storage permits.

## Result (Step 2–3)
**Theorem (computer-verified).** For every prime p ≤ 41 and every A ⊆ Z_p \ {0}, A has a valid ordering.
In fact it has a strong ordering, with all partial sums distinct and proper partial sums nonzero.

How the cases combine:
| p | sizes covered by theory | sizes covered by our search | search done with |
|---|---|---|---|
| ≤ 23 | t ≤ 20 [CDFV26], t ≥ p−3 [HOS19] (also CMPP18) | all t, 1 ≤ t ≤ p−1 | solve.c + check_indep.c |
| 29 | t ≤ 20, t ≥ 26 | 21–25 | solve.c, check_indep.c, full certificate checked by check_certs.py |
| 31 | t ≤ 20, t ≥ 28 | 21–27 (and all of 1–30 with solve.c) | same as p = 29 |
| 37 | t ≤ 20, t ≥ 34 | **all of 1–36** with solve.c; 21–33 also with check_indep.c | |
| 41 | t ≤ 20, t ≥ 38 | **21–40** with solve.c; check_indep.c on 29–37 in full and on a 1/17 job-sample of 21–28 | |

Our search covers every needed size even without HOS19. For p = 37 it also covers t ≤ 20, so that
case does not depend on CDFV26 either. For p = 41, t ≤ 20 relies on arXiv:2603.20961.

Counts (orbit representatives under A ↦ cA, c ∈ Z_p^*; each line also checks Σ|orbit| = C(p−1,t)):
- p = 29, t = 21..25: 60,118 reps.
- p = 31, t = 21..27: 765,531 reps.
- p = 37, t = 1..36: about 1.9·10⁹ reps in total (`logs/run_p37_strong.log`).
- p = 41, t = 21..40: 1.20·10¹⁰ reps (t = 21 alone: 3,282,060,210 reps covering 131,282,408,400 sets).

Zero failures everywhere, and ORBIT_OK on every (p, t) line. The hardest instance needed 8,524 DFS nodes
(p = 41, t = 39). The average was 23–600 nodes.

## Method
- **Symmetry.** Validity is invariant under A ↦ cA, since (ca_i) is valid iff (a_i) is. We enumerate one
  representative per orbit. The representative's membership vector (1∈A, 2∈A, …) is lexicographically
  maximal in its orbit, so it contains 1. The canonicity test needs only c = a⁻¹ for a ∈ A. Orbit size is
  (p−1)/|Stab|, and the sum over representatives is compared with C(p−1, t). This catches any
  enumeration or canonicity bug.
- **solve.c.** 64-bit bitset DFS. Candidate next sums are rot(R, s) & ~U; the total sum is reserved for
  the last step; in strong mode 0 is excluded. Restarts use randomised candidate order with growing node
  limits. Each ordering is re-validated by a separate plain routine before it counts. pthreads, 3 threads.
- **check_indep.c.** Written separately.
  - Jobs are split on the top 10 elements rather than the bottom ones.
  - Subsets are generated recursively.
  - The canonical test uses a different implementation (array walk y ↦ a·y), though it has the same
    definition of representative.
  - Orbit accounting includes a count of visited sets against C(p−2, t−1).
  - Search is randomised greedy plus array backtracking; validation uses boolean arrays.
  - It agrees with solve.c on every representative count it ran.
- **check_certs.py.** Validates certificate orderings from the definition alone. With `--cover`, it
  recomputes orbits in pure Python and checks that the certified sets' orbits cover all C(p−1, t) subsets.

## Certificates
- `certs/cert_p29.txt`, `certs/cert_p31.txt`: an explicit strong ordering for every orbit representative
  in the open range. check_certs.py reports COVER_OK for every t, which is a stand-alone proof of p = 29, 31
  given the published t ≤ 20 and t ≥ p−3 results.
- `certs/cert_p37_sample_hard.txt` (95,674 lines) and `certs/cert_p41_sample_hard.txt` (7,446 lines): every
  instance that needed more than 2000 (p = 37) or 3000 (p = 41) DFS nodes, plus a pseudo-random sample.
  All are valid and strong.
- p = 37 and 41: per-representative certificates would take roughly 10 GB and 300 GB, more than the disk
  allows (11 GB free). The certificate for these is therefore the pair of independent search programs
  (deterministic, re-runnable): solve.c takes about 15 minutes for p = 37 and about 2 hours for p = 41 at
  3 threads on an M3 Pro.

## Lean (`formal/Formal/Erdos/E475.lean`)
`graham_small : ∀ p prime, p ≤ 11 → GrahamFor p`, where
`GrahamFor p := ∀ A : Finset (ZMod p), 0 ∉ A → ∃ l, ValidOrdering A l`. ValidOrdering means l is
duplicate-free, l.toFinset = A, and the partial sums are duplicate-free. The proof uses `decide +kernel`
on a DFS whose output is re-checked by the decidable specification. Axioms: standard only, no
native_decide. p = 13 was too slow for the kernel (> 20 min) and was dropped. The p ≤ 41 result is not
formalised.

## Caveats
- p = 37 and 41 rest on search programs, not stored per-set certificates. Two independent implementations
  were run, plus Wilder's third, separate computation reaching the same conclusion. For p = 41, t = 21..28,
  our second program checked only a 1/17 sample (by job). The full enumeration there is solve.c alone.
- For p = 41 we rely on arXiv:2603.20961 (unrefereed preprint) for t ≤ 20.
- Novelty: Wilder's repositories already claim p ≤ 41 (Sep 2026). Our result is an independent
  replication, not a new frontier. Extending to p = 43 would need t = 21..26, about 5·10¹⁰ representatives
  and 1.3·10¹² enumerated sets. That is roughly 10 h at 3 threads with the current code and was not
  attempted within budget.
