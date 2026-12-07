# C₂(ABBB) = 8/5

This answers Halberstam–Schildkraut, *Words with Repeated Letters in a Grid*, arXiv:2511.19678, Question 9.3. The same question was re-posed at Oberwolfach (OWR 1/2026, Question 11(b)).

Status: proved, with a computer-verified exact certificate. Nothing has been committed or posted.

## Novelty check (2026-12-06/07)

- **Citations of 2511.19678.** Semantic Scholar lists none apart from a mis-linked "Cats in Cubes". The arXiv searches (title/abstract "word search", "repeated letters", stackable/slantable, and the author names) turned up only one later paper: Halberstam–Lee–Schildkraut, *Modular n-queens in higher dimensions*, arXiv:2611.14754 (Nov 2026). It cites 2511.19678 but does not address ABBB, stackability or C_d(w); a grep of its source confirms this.
- **GitHub.** `gh search code/repos` found only one relevant hit: the catalogue `10m-u/open-problems-catalog`, entries Q2463–Q2465. It lists Q9.2 and Q9.3 as **Open** (literature check dated 7 Oct 2026) and gives no solution.
- **AFTD** (`rainwangphy/aftd-platform`, 32.7k paths). No ABBB, stackable, word-search or 2511.19678 entries.
- **OMA** (`lefttosolve2/open-math-agents`, 115k paths, enumerated directory by directory). No hits.
- **Author page** (web.stanford.edu/~carlsch). The paper is still listed as "Submitted" and no update is mentioned.

## Theorem

For distinct letters A and B, C₂(ABBB) = 8/5. The supremum is attained: an extremal grid exists.

### Lower bound (known; H–S Fig. ABBB)

Take the 5×5 torus with A at the non-attacking modular-queen positions (r, −2r mod 5) and B everywhere else:

```
BBBBA
BBABB
ABBBB
BBBAB
BABBB
```

Each A is followed by BBB in all 8 directions. That gives 40 appearances on 25 cells, so the concentration is 8/5.

### Upper bound (new)

**Reduction to two letters.** Change every letter other than A to B. No appearance of ABBB is lost.

**Potential-function inequality.** Let X range over 4×4 blocks over {A,B}, and define:
- **obj(X):** the number of directions v ∈ {−1,0,1}²∖{0} such that ABBB is read along v starting from the canonical start cell of X. The canonical start is row 3 if v_r < 0, else row 0; and column 3 if v_c < 0, else column 0. This is the unique corner or edge start from which the word fits in X.
- **H:** a rational potential on 4×3 blocks.
- **V:** a rational potential on 3×4 blocks.

The certificate supplies H and V such that, for all 2¹⁶ blocks X,

  obj(X) + H(cols 0–2 of X) − H(cols 1–3 of X) + V(rows 0–2 of X) − V(rows 1–3 of X) ≤ 8/5.   (★)

**Telescoping.** Let Γ be any grid of shape ℤ/n₁ × ℤ/n₂ (any size; windows wrap). Sum (★) over all n₁n₂ translates of the 4×4 window:
- The H terms cancel, because the left 4×3 part of the window at q is the right part of the window at q − e₂. The V terms cancel in the same way.
- Every appearance (p, v) of ABBB is counted in obj exactly once: in the window whose canonical start for v is p.

Hence ct(ABBB, Γ) ≤ (8/5)|Γ|, i.e. C₂(ABBB) ≤ 8/5. ∎

**Where the certificate comes from.** (★) is the dual of the stationary (shift-invariant) LP on 4×4 windows. That LP has 2¹⁶ measure variables, horizontal and vertical marginal-consistency constraints, and optimum exactly 8/5. The dual was solved with HiGHS (interior point, no crossover). Rounding the potentials to the grid (1/840)ℤ already gives an exactly valid certificate, so no projection step was needed.

**Certificate facts.**
- 7,668 nonzero potentials.
- Common denominator 840.
- Equality in (★) holds for exactly 10 blocks. These are the 4×4 windows of the two queen tori (slopes ±2), as complementary slackness requires.

The method (stationary-LP duality on a full window) is stronger than the authors' fixed-cell weight LP of Proposition 6.2, which proved C₂(BABBB) = 8/5 but not ABBB.

## Certificate and verification

| file | role |
|---|---|
| `cert_ABBB.csv` | the certificate: `kind,pattern,value` with kind H (4×3) or V (3×4), pattern rows over A/B separated by `/`, value p/q. SHA-256 `8325d167c229b840fe611b7068604571470284e0e54617d80ff0795c9c0d0697` |
| `check_abbb_py.py` | checker 1: pure Python with `fractions.Fraction`. Row-major string handling; obj computed by reading strings |
| `check_abbb.c` | checker 2: C with `__int128`. Column-major bit encoding; computes its own common denominator and checks 5·(D·LHS) ≤ 8D |
| `cert_abbb.py` | generator: HiGHS dual solve, then rationalisation |
| `lp2d.py` | stationary primal LP. As a sanity check it reproduces C₂(AB)=3, C₂(ABB)=2 and C₂(ABA)=3 on 3×3 windows |

Both checkers report **CERTIFICATE VALID**: max LHS = 8/5 exactly, with 10 tight blocks. As a negative control, perturbing a single potential by 1/10 makes both checkers report INVALID. To reproduce:

```
python3 check_abbb_py.py cert_ABBB.csv      # ~2 s
cc -O2 -o check_abbb check_abbb.c && ./check_abbb cert_ABBB.csv
```

The two checkers share only the CSV format; the window and potential conventions are re-derived independently in each. A Lean `decide` check over the 2¹⁶ inequalities would be a natural third check; it has not been done.

**Consequences.**
- ABBB is the last ≤4-letter word for which H–S Question 2.5 (attainment of C₂) was open. It is now settled in 2D: the supremum is attained, by the 5×5 queen torus.
- C₂(ABBB) = 16/5 · C₁(ABBB). This lies strictly between the stackable value 3/2 and the slantable value 2.

---

## Stretch goals (partial, stopped on coordinator instruction)

### #5: Is ABB 3-stackable, i.e. C₃(ABB) = 6? Undecided.

**New rigorous upper bound: C₃(ABB) ≤ 6.3658.** The previous best known bound was the trivial (13/2)·C₁ = 26/3 ≈ 8.67. A (6, 6.3658] gap remains.

**How the bound is proved.**
- Use 3×3×3 windows, with objective c(P) = [centre is B] · #{the 13 antipodal neighbour pairs with exactly one A}.
- A single slab potential f on 3×3×2 slabs is used for all three axes. f is a sum of terms on the 2×3 transverse "half" and "plus" sub-shapes, symmetrised under the cube group.
- The bound is c(P) + Σ_axes f(lo) − f(hi) ≤ 6.3658 for all 2²⁷ windows. It telescopes exactly as in the 2D case.

**Certificate.**
- File: `cert_ABB3d_upper6.3658_int64.bin`, holding int64 values of f·10⁶ indexed by slab bits 9s+3a+b.
- It was checked exactly over all 2²⁷ windows by `check3.c`, giving max = 6365800/10⁶.
- Only one checker has been run on this bound; the 2D-style second checker has not been written.

**LP results.**
- The LP for this restricted potential family converged to 6.36580. So this family cannot reach 6.
- A plus+quadrant family converged to about 6.48.
- The full potential space (17,284 orbit variables, about 2.8M pattern orbits) was too slow to solve under machine contention (load average 50–120). It is the next thing to run, using `cpstab.py 3d` with the oracle `sep3.c`.
- Construction search (simulated annealing, `sa.c`) and all linear (ℤ/m)³ grids up to m = 7 found nothing above 6.

### #10: 5-letter words (Q9.1). No class decided.

**Undecided classes.** The paper says 15 classes are undecided, not 16 as the brief stated (2 are known non-stackable and 14 stackable):

AAABB AAABC AABAB AABAC AABBC AABCA AABCD ABAAB ABAAC ABACB ABBBA ABBBC ABBCA ABBCD ABCAD

**Brief correction.** 2-stackable means C₂ = 3·C₁, not 4·C₁. So stackability needs an LP upper bound, and non-stackability needs a construction. The brief had these the wrong way round.

**Constructions.** Simulated annealing on all tori up to 12×12 (`search5.py`, `search5_run1.txt`) found nothing above 3·C₁ for any of the 15 classes. This is weak evidence that most of them are stackable.

**AAABB.** The 5×5 D4-symmetrised stationary LP with 3-row-band potentials (`cpstab.py 2d AAABB`, oracle `sep2.c`) reached a valid upper bound of 1.2047 against the target 6/5. It was still decreasing when stopped, and the bound is not exactly certified.

**Words over 3 or 4 letters** need a different relaxation: 5×5 windows over 3 letters are too large to handle.

## Files

- `words5.py`: class enumeration and C₁.
- `sa.c`, `search5.py`: construction search.
- `sep2.c`, `sep3.c`, `cp2d.py`, `abb3d.py`, `cpstab.py`: symmetry-reduced dual cutting-plane solvers with in-out stabilisation.
- `check3.c`: exact 3D checker.
- `src_dl/`: arXiv sources of 2511.19678 and 2611.14754.
