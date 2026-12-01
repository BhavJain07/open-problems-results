# ETP 677 ⇒ 255 for finite magmas: attempt report

Eq 677: x = y◇(x◇((y◇x)◇y)).  Eq 255: x = ((x◇x)◇x)◇x.
Question (ETP Problem 8.1, arXiv 2512.07087): is there a finite magma satisfying 677 but not 255?
Status before and after this attempt: OPEN. See STATUS_CHECK.md for the literature and community state as of
2026-11-29: an active ICARM database of 8524 677 magmas, all satisfying 255; counterexamples excluded for
|M| ≤ 11 (Nov 2026); size 12 in progress.

**Outcome: PARTIAL / no counterexample.** We found no counterexample. What we contributed:
1. A short Lean-verified *fibre reduction lemma*. It explains why fibrations over idempotent classes are useless and
   points the search at fibrations over the idempotent-free Tao base B31.
2. Exhaustive, mostly SAT-based negative results for a structured class: 677 magmas fibred over B31 = (Z/31,
   x◇y = 5x−4y+1) with a translation-lifting automorphism, at orders 62–186. The case list is below.
   It extends a Zulip experiment by Reinke (Nov 2025), which covered trivial holonomy and fibres < 4 without the
   ¬255 constraint.
3. An independent reproduction of "no counterexample of order ≤ 9" with our own C model finder. Order 10 got 88 of
   97 cases; the reproduction is incomplete, and the community result already covers it.

Everything is in `open-problems/etp-677-255/`: `src/` holds the code, `logs/` the raw solver logs and
`ext/` the downloaded community data. The Lean file is `formal/Formal/ETP/E677.lean`.

## 1. Proven lemmas (Lean, sorry-free, standard axioms only)
`formal/Formal/ETP/E677.lean`. Check with `cd formal && lake env lean Formal/ETP/E677.lean`. Axioms used: propext,
Classical.choice, Quot.sound.
- `leftMul_bijective`: in a finite 677 magma every L_y is bijective (blueprint 13.1(i)).
- `fixer_eq`: if y◇x = x then y = (x◇x)◇x (blueprint 13.1(ii)). Our proof: 677 at (x,y) together with y◇x = x
  gives x◇(x◇y) = x by left cancellation. 677 at (x,x) gives x◇(x◇((x◇x)◇x)) = x. Cancelling L_x twice gives
  y = (x◇x)◇x. Hence `eq255_at_iff`: 255 holds at x ⇔ ∃y, y◇x = x.
- **Fibre reduction** (`fixer_mem_fibre`, `eq255_at_iff_fibre`). Let f: M → Q be a homomorphism of finite 677
  magmas with f(x) idempotent in Q. Then every fixer y of x (y◇x = x) lies in the fibre f⁻¹(f x).
  Proof: f(y)◇f(x) = f(x), so f(y) = (f x◇f x)◇f x = f x by `fixer_eq` in Q.
  - Corollary 1: the fibre over an idempotent is a submagma. So if 255 fails at x in M, it already fails in that
    smaller 677 magma.
  - Corollary 2: a *minimal* counterexample M has no proper nontrivial congruence whose class of a failing point is
    an idempotent of the quotient.
  - Consequences for searches: (i) every "fibre bundle over the 5-element / AG(2,q) / other idempotent base"
    construction in the ICARM database is useless for finding a counterexample of new size. Its failing fibre would
    be a smaller counterexample. (ii) Over a base whose idempotent fibres are 677 magmas, the fibre size must lie in
    the 677 spectrum. For example, M fibred over the 7-element models (0 is idempotent) needs |fibre| ∈
    {1, 5, 7, 9, ...}, which explains why our F7×S searches with |S| = 2, 3 were UNSAT instantly. (iii) The natural
    bases are idempotent-free 677 magmas. Among affine translation-invariant models over F_p, p < 140, the only
    one with c ≠ 0 is Tao's B31: x◇y = 5x − 4y + 1 mod 31. We checked this by brute force over all α+β = 1, c = 1.
  - Sanity checks `model5_eq677`, `model7_eq677`, `model7_eq255` are proved by `decide`.

## 2. Tools
- `src/gen.py`: direct SAT encoding. Variables M(x,y,z). Auxiliaries P(y,x,b) ⇔ (y◇x)◇y = b and Q(y,x,c) ⇔
  x◇b = c, with both implication directions (valid on the intended assignment). Constraints: Q(y,x,c) → y◇c = x;
  rows are permutations; optional automorphism σ (variables only for ⟨σ⟩-orbit representatives of pairs, with the
  stabiliser constraint on values); optional domain restriction (fibration); optional failing point x0 with
  ¬M(y,x0,x0) for all y. Solver: CaDiCaL 3.1.0. Certificates: DRAT verified by drat-trim (`src/certify.sh`).
- `src/encode_check.py`: soundness test for the encoding. It takes a *known* model in the class (the product B×F5
  with the lifted automorphism) and checks that its intended assignment satisfies every emitted clause. Results:
  F7a×F5 and F7b×F5 with the λ = 3 lift: 599,575 clauses, 0 violated. B31×F5 with the translation lift, k = 5:
  38,697,300 clauses, 0 violated (`logs/encode_check_F31_5.log`).
- `src/m677.c`: our own exhaustive DFS model finder. It propagates on 677 instances, on the derived identity
  x = (y◇x)◇((y◇(y◇x))◇y) (blueprint 13.1(iii)), on row-permutation constraints (singletons and hidden singles) and
  on automorphisms. It reproduces the known counts: 6 labelled models of order 5, 1680 of order 7 (two
  isomorphism classes, each with |Aut| = 6), and none of order 6.
- `src/check.py`: independent brute-force checker for 677 and 255 on a Cayley table.
- `src/split_l0.py`: unrestricted counterexample search at order n, split by the cycle type of L_0 at a failing
  point 0 (L_0 is relabelled to consecutive cycles, with 0 first). This covers every 677 magma with a 255-failure,
  up to isomorphism.


## 3. Main negative result: fibrations over Tao's idempotent-free base B31
B31 = (Z/31, x◇y = 5x − 4y + 1) is a 677 magma that satisfies 255 and has no idempotent. By §1, it is the natural base
for a counterexample of order 31k. Fibres can have any size k, because no fibre is a submagma.

**Class T(k).** T(k) consists of the 677 magmas M with a surjective homomorphism π: M → B31 and an automorphism σ of M
with π∘σ = τ∘π, where τ(g) = g+1. The automorphism makes all fibres the same size k, so |M| = 31k.

Normal form: choose φ_g = σ^g∘φ_0 as fibre labellings. Then M lives on Z/31 × {0..k−1}, and σ(g,s) = (g+1, s) for
g ≠ 30 and σ(30,s) = (0, ρ(s)). The *holonomy* ρ ∈ Sym(k) is determined up to conjugacy, so there is one case per
cycle type. If 255 fails somewhere, then applying σ^{−g} moves the failure to fibre 0. Relabelling by the
centraliser of ρ then lets us assume the failing point is (0, s0), with s0 the first point of a cycle of the
relevant length. The encoding: projection as a domain restriction, σ through orbit variables, and failure as
¬(y◇(0,s0) = (0,s0)) for all y.

Results (`results/fib_summary.txt`, raw lines in `logs/batch*.log`; DRAT certificates in `results/certificates.txt`):

| k | order | cases (cycle type of ρ × s0) | result |
|---|---|---|---|
| 2 | 62 | 2 | all UNSAT, DRAT-verified. Even without ¬255 there is no 677 magma in T(2) |
| 3 | 93 | 4 | all UNSAT, DRAT-verified |
| 4 | 124 | 7 | all UNSAT; 6 DRAT-verified, ρ = id solver-only (CaDiCaL, 1505 s) |
| 5 | 155 | 12 | 11 UNSAT (10 DRAT-verified, (2,2,1)/s0=0 solver-only, 746 s); **ρ = id UNKNOWN** (1800 s) |
| 6 | 186 | 19 | 14 UNSAT, all DRAT-verified; **UNKNOWN: ρ = (6), (5,1)/s0 in the 5-cycle, (3,3), (2,2,2), id** |

**Theorem (computer-assisted).** There is no finite magma that satisfies 677, fails 255, and belongs to T(k) for
k ≤ 4. For k = 5 the same holds except possibly with trivial holonomy, and for k = 6 except for the five listed
holonomy cases. Certificates: 36 DRAT proofs checked by drat-trim (all "s VERIFIED"), with CNF SHA-256 prefixes
recorded; plus 2 solver-only UNSAT verdicts (k=4 ρ=id; k=5 ρ=(2,2,1), s0=0). Proofs were deleted after checking to
save disk. They can be regenerated deterministically with
`src/certify.sh F31 k --trans --hol ρ --s0 s0`.

**Without any symmetry assumption** (any 677 magma M with a homomorphism onto B31 whose fibres all have size k;
fail point normalised to (0,0) via the base translations):
- k = 2 (order 62): UNSAT with ¬255, *and* UNSAT without it. So no 677 magma of order 62 maps onto B31 with
  fibres of size 2. (CaDiCaL, 16M clauses, 8–9 s, solver-only.)
- k = 3 (order 93): UNSAT with ¬255 (80.6M clauses, 31 s, solver-only).

Context: Reinke (Zulip, Nov 2025) excluded B31 extensions of the special form (x◇y, s◇_{x−y}t) with |S| < 4 using z3,
without the ¬255 constraint. That is trivial holonomy only, and the form is narrower than ours. Our cases extend this
to all holonomies, to k ≤ 6 (with exceptions), and to the symmetry-free fibration for k ≤ 3.

## 4. Fibrations over the 7-element bases (inconclusive)
Base F7a: 4x+3y, or F7b: 4x+y, over F7. Both are non-idempotent except at 0. The fibre over 0 is a 677 submagma, so
k ∈ spectrum. We fixed it to the 5-element model (k = 5, order 35) and put the failure at (1,0); g0 = 0 is
impossible by §1. With or without the λ = 3 scalar lift, CaDiCaL ran 30–60 min per case with no verdict (UNKNOWN).
Our own DFS was also too slow there: it could not even rediscover the product model F7×F5 in 2 min.

## 5. Unrestricted small orders (reproduction)
`src/split_l0.py` with `src/m677.c`. Order ≤ 9: all L_0 cycle-type cases EXHAUSTED, so there is no counterexample
(n = 9: 67 cases, 321 s; `logs/l0split_n9.log`). Order 10: 88 of 97 cases exhausted with no model
(`logs/l0split_n10*.log`); the cases with an L_0-cycle of length ≥ 6 through 0 timed out under our budget. The
community result (no counterexample of order ≤ 11, Kissat + DRAT) already covers both. These runs are uncertified
reproductions; m677 emits no proofs.

## 6. Honest assessment
- No counterexample was found and no proof was found. The problem remains open.
- The new content is modest:
  - the fibre-reduction lemma, formalised in Lean (it may well be folklore among ETP participants; we did not find it
    stated);
  - the certified exclusion of counterexamples in the B31-fibred, translation-equivariant class through order 124,
    and mostly through order 186;
  - the symmetry-free exclusion for orders 62 and 93.
- Caveats:
  - The SAT encoding is our own. Its soundness rests on the clause-by-clause check against known models (§2) and on
    the small-order reproductions. DRAT certifies only "this CNF is UNSAT", not that the CNF faithfully encodes the
    class.
  - Cases marked solver-only or UNKNOWN are not results.
- Patterns:
  - Failures at a point inside a nontrivial ρ-cycle are refuted in seconds; the hard cases are fixed points of ρ.
  - Even without ¬255, T(2) and the symmetry-free k = 2 fibration are empty, which hints that small fibres over B31
    are rigid.
  - Deciding the trivial-holonomy cases k = 5, 6 needs better symmetry breaking (fibre relabelling) or the
    community's specialised solver.

## Files
- `STATUS_CHECK.md`: literature and community status.
- `src/`: gen.py, fib.py, run1.py, check.py, encode_check.py, certify.sh, m677.c, spec.py, go.sh,
  split_l0.py, batch scripts.
- `logs/`: all solver output. `results/fib_summary.txt`, `results/certificates.txt`.
- `ext/`: downloaded community data: ICARM manifest (8524 models, all satisfy 255), Zulip thread text,
  memoryleak47/eq677 clone. Untrusted and unmodified.
- `formal/Formal/ETP/E677.lean`.
