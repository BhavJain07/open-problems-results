# Erdős Problem #734: PBDs in which every block size occurs O(√n) times

**Status: OPEN. Not solved here.**

We found no construction and no impossibility proof. The obstruction results in §§2–3 were proved
independently in this session. A same-day race check then showed they are **essentially all already
known**: they are subsumed by the literature and by Cinna Davis's partial-results page from
26 Nov – Dec 2026 (§1b). Each result is labelled with its novelty status.

The parts of this folder that are reusable:
- the C checker and a 245-instance experiment;
- a small Lean file of standard-axiom PBD counting lemmas.

See STATUS.md for the summary and STATUS_CHECK.md for the race check.

## 1. Statement

Source: [Er81, p. 35]. Erdős writes: "this will probably not be very difficult to prove but so far I
was not successful".

A *pairwise balanced design* (PBD) on [n] is a family A_1,…,A_m ⊆ [n] in which every pair of
points lies in exactly one A_i. It is *non-trivial* if no block equals [n]. Following
formal-conjectures, every block has size at least 2.

**Problem.** For all large n, find a non-trivial PBD on [n] such that
b_t := #{i : |A_i| = t} = O(√n) for every t.

The formal-conjectures statement (`FormalConjectures/ErdosProblems/734.lean`) reads:
`∃ C > 0, ∀ᶠ n, ∃ H, H.IsPairwiseBalancedDesign ∧ (∀ e ∈ H, e.card < n) ∧ ∀ t, #{e ∈ H | e.card = t} ≤ C√n`.

**Why √n is the threshold.** de Bruijn–Erdős [dBEr48] gives m ≥ n for non-trivial PBDs. Below,
T is the largest block size. Since T = O(√n) is forced (Prop. A), some t has b_t ≥ m/T ≫ √n
unless the design uses about √n distinct sizes.

Throughout, write
- C for the constant in b_t ≤ C√n;
- r_x for the number of blocks through point x;
- I = Σ_B |B| = Σ_x r_x.

## 1b. Prior work (found in the 3 Dec 2026 race check)

**Under another name.** The problem is the **Erdős–Purdy conjecture**:
- Erdős–Purdy (1978) proved f(n) = O(n^{3/4}) by random restriction of a projective plane, with
  the probability estimates omitted. Here f(n) = min over non-trivial PBDs on [n] of max_t b_t.
- They conjectured f(n) = c√n + o(√n), their equation (5).
- Erdős restated the O(√n) question in [Er81], and again with Duke, Fowler and Phelps in 1985.
- Gyárfás (2002) lists it as Conjecture 1 in §2. He credits Blokhuis, Szőnyi and Wilbrink with the
  concentration obstruction to the plane-restriction construction.

These citations come from Davis's page and were not re-read in the originals.

**Recent work**, all partial:
- **MalekZ/Zribi** (forum, 30 Apr 2026): a conditional construction from a "flat sloped
  shifted-correlation code", plus 13 failure modes.
- **Bado** (Sep 2026): a fractional solution and difference packings, but no exact cover.
- **OMA** (lefttosolve2/open-math-agents): only reductions.
  - R2 and R1 are the integer-core bridges; R1.H1 is proved.
  - R1.H2.R1 is a conditional "window histogram plus random sampling" reduction.
- **Cinna Davis**, itsdavis.com/solved-conjectures, entry "Erdős–Purdy conjecture" (issue 780, from
  26 Nov 2026). It proves, among other things:
  1. **Limiting profile.** If M := max b_t ≤ α√v, then the normalised size measure is supported on
     [0,1], has density at most α and has second moment 1. Hence liminf F(v)/√v ≥ 3.
  2. **Arithmetic and regularity bound.** If g divides k·b_k for all k (for example, g is the gcd of
     the orbit sizes of any automorphism group), then M ≥ c·v^{1/4}·√(g/d(g)). So point-transitive
     designs give M ≥ v^{3/4−o(1)}, and abelian point-transitive ones give M ≥ v.
  3. **Restrictions of planes.** For restrictions of any plane of order q with v ≥ 32(q+1),
     M = Ω(v^{3/4}). For prime-order Desarguesian planes, M = Ω(v^{5/7}) uniformly, and
     M = Θ(v^{3/4}) using Lewko 2026.
  4. **Representability over any field.** Any design represented over any field has
     M ≫ v^{1/2+ε}.
  5. **Reductions.** A window criterion (equivalent to OMA's) and a restriction theorem that reduces
     the problem to orders with bounded consecutive ratios.

  The page says explicitly that the general question is open.

**How our results compare.**

| Ours | Davis's result that covers it |
|---|---|
| Prop. A | Davis (1), which is sharper |
| Lemma 1 for planes | Davis (3) and Blokhuis–Szőnyi–Wilbrink. Our S(2,K,N) version is a routine generalisation |
| Prop. C | Davis (2): a semiregular group of order s has every orbit size divisible by s, so g ≥ s |
| Prop. D | Davis (4), which is far stronger |

## 2. Necessary structure of any solution (Prop. A)

Two exact facts are used. Both are proved in Lean, in `formal/Formal/Erdos734/Basic.lean`.
- **(F1)** Σ_B |B|(|B|−1) = n(n−1). Lean: `IsPBD.sum_card_mul_pred`.
- **(F2)** If x ∉ B then r_x ≥ |B|. Lean: `IsPBD.card_le_degree`.

**Prop. A.** Suppose b_t ≤ C√n for all t, and n ≥ n_0(C). Then:
1. there are at least √n/C distinct block sizes;
2. m = Θ(n), more precisely n ≤ m ≤ K C n;
3. T ≤ K√n with K = 8C^{1/3};
4. every point off a largest block has degree at least T.

*Proof.*
- **Part 1.** Since m ≥ n and each size class has at most C√n blocks, at least n/(C√n) sizes occur.
- **Part 4.** This is (F2).
- **Part 3, convexity step.** Let A = C√n. Take u = ⌊√(I/A)⌋ − 1. Blocks of size at most u
  contribute at most A·u(u+1)/2 ≤ I/2 to I, so the larger blocks contribute at least I/2. Each larger
  block has |B| > u, so Q := Σ|B|² ≥ u·I/2.
- **Part 3, bounding I.** Now Q = n(n−1) + I ≤ 3n², because I ≤ n(n−1). So u ≤ 6n²/I, that is
  √(I/A) − 2 ≤ 6n²/I. Multiplying by I gives I^{3/2} ≤ √A(6n² + 2I) ≤ 8√A·n², hence
  I ≤ 4C^{1/3}·n^{3/2}.
- **Part 3, case T ≤ n/2.** By (F2), I ≥ (n−T)T ≥ nT/2, so T ≤ 8C^{1/3}√n = K√n.
- **Part 3, case n/4 < n−T < n/2.** Then I ≥ T(n−T) ≥ n²/8, which contradicts the bound on I.
- **Part 3, case s := n−T ≤ n/4.** Each of the s points off the largest block has r_x ≥ T blocks, and
  Σ_{B∋x}(|B|−1) = n−1. So at least 2T−n+1 of those blocks have size 2. This gives
  b_2 ≥ s(n−2s+1)/2 ≥ n/4 > C√n, a contradiction.
- **Part 2.** The lower bound is de Bruijn–Erdős. The upper bound is m ≤ (number of sizes)·C√n ≤ T·C√n.

∎

So a solution has the following shape:
- it looks like a projective plane of order about √n, with about n lines of size Θ(√n);
- its line sizes are spread over Θ(√n) distinct values;
- most incidences come from lines of size ε√n or more, so the incidence count is a constant fraction
  of the Kővári–Sós–Turán maximum.

## 3. Obstructions

### Lemma 1: dense subsets of Steiner systems are concentrated

Let (P, 𝓛) be a Steiner system S(2, K, N), with M = N(N−1)/(K(K−1)) lines. Let S ⊆ P with |S| = n,
and put x_L = |L ∩ S|. Then:
- Σ_L x_L = n(N−1)/(K−1);
- Σ_L x_L(x_L−1) = n(n−1) (Lean: `IsPBD.sum_inter_card_mul_pred`);
- with μ = nK/N the mean, the variance over all M lines is

  σ² = μ − nK[ (N(n+K−1) − nK) / (N²(N−1)) ] ≤ μ.

  The bracket is non-negative because N(n+K−1) − nK = (N−K)n + N(K−1) ≥ 0.

**Corollary 1.** Suppose μ ≥ 8, that is n ≥ 8N/K. Then the induced PBD on S has some block size
occurring at least 3M/(4(4√μ+1)) times.

*Proof.* By Chebyshev, at least 3M/4 lines satisfy |x_L − μ| < 2√μ. That window holds at most
4√μ+1 integers, all of them at least μ − 2√μ ≥ 2. ∎

**Consequences.**
- **Planes.** For S ⊆ PG(2,q) with |S| ≥ 8q+8 (so μ ≥ 8), the largest multiplicity is at least
  0.1·q^{3/2}, which is at least 0.05·√q·√n.
- **General Steiner systems.** The bound exceeds √n by a factor ≳ √K.
- **The case of bounded K.** Then T ≤ K, so (F1) gives n(n−1) ≤ C√n·K³, which is impossible for large n.

So **no subset of any Steiner 2-design with μ ≥ 8 is a solution.** Several natural families are
special cases:
- truncated or punctured projective and affine planes;
- planes with lines or arcs deleted;
- "graded density" subsets;
- unions of Baer subplanes from a Baer partition;
- subsets of PG(d,q) of size ≳ q^{d−1}.

A density gradient does not help. On PG(2,97), keeping column x of AG(2,97) with probability x/97
still gives σ² = 24.2 ≈ q/4 (see §5).

Below the μ ≥ 8 threshold, S ⊆ PG(2,q) has |S| = O(q). That is no restriction at all: it just says
the design embeds in some plane.

### Proposition C: no regular, or large semiregular, automorphism group

**Statement.** Let n ≥ n_0(C, ε). No solution admits an automorphism group G that acts
semiregularly on points with |G| ≥ n^{1/2+ε}. In particular no solution has a point-regular group,
so cyclic designs and abelian or non-abelian difference families are all excluded.

*Proof.*
- **Orbit sizes.** The G-orbit of a block B contains |G|/|G_B| blocks, all of size |B|. So
  |G|/|G_B| ≤ C√n, which gives |G_B| ≥ |G|/(C√n).
- **Divisibility.** G_B acts semiregularly on B, so |G_B| divides |B|.
- **Counting sizes.** Every block size has the form c·d, where:
  - d divides |G| and d ≥ |G|/(C√n);
  - c ≤ T/d ≤ K C n/|G|.

  So there are at most K C n τ(|G|)/|G| distinct sizes.
- **Conclusion.** Since τ(g) = g^{o(1)}, this is o(√n) when |G| ≥ n^{1/2+ε}. That contradicts
  Prop. A(1).

∎

The borderline case left open is a semiregular group of order about √n with about √n point orbits.
This is the "partial difference matrix" framework of §4.

### Proposition D: no real or complex planar realisation

**Statement.** For n ≥ n_0(C), no solution is the linear space spanned by n points of R². The same
holds over C², using Tóth's or Zahl's version of Szemerédi–Trotter.

*Proof.*
1. **Small blocks.** Take ε = (3/(4C))^{1/3}. Blocks of size below ε√n contribute at most
   C√n Σ_{t<ε√n} t² ≤ n²/4 + o(n²) to (F1).
2. **Large blocks.** So blocks of size at least ε√n carry at least n²/2 of Σ|B|². Each has size at
   most K√n, so there are at least n/(2K²) of them.
3. **Szemerédi–Trotter.** The number of k-rich lines is O(n²/k³ + n/k). With k = ε√n this is O(√n),
   a contradiction.

∎

The same argument kills realisations in F_p² wherever a Szemerédi–Trotter bound with the
real-case exponent holds (Stevens–de Zeeuw range, n ≪ p^{8/5}, up to their weaker exponents).
So solutions are "non-Euclidean" in the same sense projective planes are.

### Other dead ends (each checked by hand)

- **Wilson-type inflation** of a master PBD by weights w using TD(k,w):
  - every master line contributes w² blocks of one size;
  - forcing w² ≤ C√n kills ingredient TDs with k ≫ w;
  - variable weights only reproduce Lemma 1 inside each ingredient.
- **Transversal designs with truncated groups.** These are subsets of AG(2,q), so Lemma 1 applies.
  The TD version gives σ² ≤ n/g.
- **Adding points at infinity to an affine plane, beyond one per parallel class.**
  - The partition condition forces the attached sets to be constant on parallel classes.
  - The solution space of N·F = const·1 has dimension q+1 and is spanned by the class indicators.
- **Vector-space partitions and switching of Desarguesian spreads, such as André/Hall derivation.**
  - Block sizes are powers of p.
  - Requiring b_t ≤ C√n forces every part to have dimension exactly half, which makes the design
    uniform.
- **"Arc + matchings" extension** (a set S meeting every block in 0 or 2 points). Edge multiplicities
  would need Var(p_e) = p̄², and then about a third of the edges must have p_e = 0. That gives
  Θ(n) blocks of size 2.
- **Gluing closed subspaces.** If [n] = X ⊔ Y with X and Y both closed, then b_2 ≥ |X||Y|. So a
  solution contains no two large complementary subspaces.

## 4. The surviving framework: partial difference matrices

Let G be a group of order g ≈ √n acting semiregularly with k ≈ √n point orbits, so points are
[k] × G. A solution invariant under G is equivalent to the following (up to blocks inside a single
orbit):
- an N × k array over G ∪ {∗}, with N ≈ 3k rows;
- for every two columns, the differences over the rows where both entries are non-∗ hit each
  element of G exactly once;
- the row weights (numbers of non-∗ entries) are spread over [2, ~k], with O(1) rows of each weight.

The domain hypergraph is a 2-(k, K, λ = g) design. When k ≈ g it needs about 3g rows, with each
column non-blank in about 1.5g rows and pairwise correlation about 1/3.

Two variants fail:
- **Affine entries** (f_r(c) = a_r c + b_r) force each slope class to be a λ = 1 PBD on the columns.
  That gives at least g·k rows, which is impossible.
- **Hadamard or Boolean (±1-character) domains** have column correlation 0. By Parseval the row
  weights concentrate, which is MalekZ's "Boolean-modulated Parseval" failure mode.

Neither a positive construction nor an impossibility proof was found for this framework.

## 5. Computation

`scripts/pbd734.c` is written in C. Build it with `cc -O2 -o pbd734 pbd734.c -lm`.

- `pbd734 check FILE` verifies an arbitrary design:
  - every pair is covered exactly once;
  - every block has 2 ≤ |B| < n;
  - it prints the profile and max_t b_t / √n.
- `pbd734 planes 100 734` builds PG(2,q) for every prime power q ≤ 100. It implements GF(p^e) by
  searching for an irreducible polynomial and checks the field axioms by finding all inverses.
  For each q it runs 7 subsets:
  1. the full plane;
  2. random subsets of density 0.25;
  3. random subsets of density 0.5;
  4. random subsets of density 0.75;
  5. the affine "triangle";
  6. the complement of about q/2 random lines;
  7. the graded-density subset.

Results are in `results/planes_q_le_100.txt` (245 instances, 35 values of q):
- all 245 induced designs pass the PBD check;
- both identities of Lemma 1 hold exactly in all 245;
- σ² ≤ μ holds in all 245;
- the Corollary 1 lower bound applies to 184 instances (those with μ − 2√μ ≥ 2) and holds in all 184;
- the observed max_t b_t/√n grows with q (q = 97: between 11 and 135 across the families).

Runtime is about 6 s.

## 6. Assessment

**Not solved, and not close.**

The best known bounds are √n·(3 − o(1)) ≤ f(n) ≤ O(n^{3/4}):
- the lower bound is Davis's, building on de Bruijn–Erdős;
- the upper bound is Erdős–Purdy.

Our independent analysis reaches the same picture as the literature. Every "structured" source is
excluded:
- dense restrictions of Steiner systems and planes;
- large-gcd orbit structures, which include point-regular groups and semiregular groups of order
  n^{1/2+ε};
- representations over fields, where Davis's result is stronger than our Euclidean one.

A solution would have to be a projective-plane-like linear space with about 3n lines. Its line
sizes would be asymptotically uniform on [0, √n], it would have low symmetry, and it would not be
representable over any field.

The surviving routes are:
- the partial difference matrix framework with a group of order about √n (§4; compare Zribi's
  codes);
- the window criterion plus random restriction (OMA and Davis).

Neither produced anything here.

**New results: none of substance.**
- Lemma 1 for arbitrary Steiner systems S(2,K,N), as opposed to planes, is a routine extension.
- The negative analyses in §3 ("other dead ends") and §4 are informal notes, not theorems.

A paper is therefore **not** warranted.

## References
- [Er81] P. Erdős, On the combinatorial problems which I would most like to see solved, Combinatorica 1 (1981) 25–42.
- [dBEr48] N. G. de Bruijn, P. Erdős, On a combinatorial problem, Indag. Math. 10 (1948) 421–423.
- P. Erdős, G. Purdy, Some combinatorial problems in the plane, J. Combin. Theory Ser. A 25 (1978) 205–210 (eq. (5), Thm 2; cited via Davis).
- A. Gyárfás, survey with the problem as Conjecture 1, §2 (2002; cited via Davis).
- P. Erdős, R. Duke, J. C. Fowler, K. T. Phelps (1985), on the number of distinct block sizes (cited via Davis).
- C. Davis, "Erdős–Purdy conjecture", https://itsdavis.com/solved-conjectures/results/erdos-block-size-multiplicity/ (accessed 2026-12-03).
- M. Zribi (MalekZ), erdosproblems.com/forum/thread/734, 30 Apr 2026.
- Szemerédi–Trotter (1983); Tóth (2015) / Zahl (2015) for C²; Stevens–de Zeeuw (2017) for F_p².
