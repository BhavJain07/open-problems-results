# On the Berndt–Bhat–Meyer–Xie–Zaharescu sum S(p): identities, an upper bound, and computations

**Status: NO PROGRESS on Conjecture 1.1, which is still open.**
- The analytic upper bound in §3 turned out to be already claimed by github.com/samsonmaximus/theta-sum (Theorem 1.1, same constant).
- That repository also claims S(p) = ½p log p + O(p(log p)^{19/20}), which gives Conj 1.1 only for p beyond an ineffective threshold.

Notation:
- k is an odd prime.
- g(x) = (−1)^{⟨x⟩_k}, where ⟨x⟩_k ∈ [0,k) is the least residue of x mod k.
- s(h,c) is the classical Dedekind sum.
- H_odd(n) = Σ_{j odd ≤ n} 1/j.

## 1. Elementary reductions (all checked numerically against the definition for k < 3000)
1. Odd h contribute nothing, because S(h,k) = 0 when h and k are both odd (paper, Prop. 7.5). For j odd, ⌊hj/k⌋ ≡ h + ⟨hj⟩ (mod 2). Together these give
   S(k) = −½ Σ_{x,y ∈ (Z/k)^*} g(x) g(y) g(xy).
2. Column form:
   S(k) = Σ_{j odd ≤ k−2} Q(j), where Q(j) = Σ_{h=1}^{k−1} (−1)^{⌊hj/k⌋}.
   Here Q(j) = 0 for j even, and Q(j) = S(k−j, k).
3. Reciprocity gives (k−1)/2 − Σ_{n even<k} S(k,n). Since S(d,c) has period 2c in d, this also yields an O(k log k) exact algorithm for S(k) (`s_fast2.c`).

## 2. Dedekind-sum identities (possibly new; not novelty-checked)
**(a) Column identity.** For j odd, summation by parts and the Fourier series of the square wave give
   Q(j) = k/j − 1 + 2 D(k,j),
where D(k,j) = Σ_{t=1}^{j−1} (−1)^t ((tk/j)) = (1/2j) Σ_r cot(πr/j) tan(πkr/j) = 2s(k,j) − 4s(2k,j).
Hence
   S(k) = k·H_odd(k−2) − (k−1)/2 + 4 Σ_{j odd ≤ k−2} [ s(k,j) − 2 s(2k,j) ].

**(b) Applying Dedekind reciprocity to (a).** The main terms cancel exactly, leaving
   **S(k) = 8 Σ_{j odd<k} s(j, 2k) − 4 Σ_{j odd<k} s(j, k).**
This was verified with exact rationals for k ≤ 43 (`ab.py`).

**(c) Cotangent form.**
   S(k) = (2/k) Σ_{r,j odd<k} cot(πr/2k) cot(πrj/2k).
An equivalent form is S(k) = 8P₁ − 20P₂ + 8P₄, with P_a = Σ_{m<k/2} s(am,k).

## 3. Upper bound (already claimed elsewhere)
Fourier analysis on Z/k, using ĝ(m) = (i/k) tan(πm/k), gives the identity
   S(k) = −(1/2k) Σ_{m=1}^{k−1} tan(πm/k) W(m), where W(m) = Σ_x (−1)^x tan(πmx/k).
This identity was verified numerically for k < 1500.

To bound it, note |W(m)| ≤ Λ := Σ_y |tan(πy/k)| ≤ (4k/π)(1 + ½ log k). This gives
   |S(k)| ≤ (2/π²) k (log k + 2)².
The bound is attained to within a factor of about 0.46 for k < 1500. It proves the upper half of the paper's Conj 3.3. **Prior claim:** samsonmaximus/theta-sum, Theorem 1.1, identical.

## 4. Heuristics and why the lower bound is hard
- Numerically, S(p)/p − H_odd(p) lies in [−2.36, 1.6] for p < 2·10⁵, drifting slowly. This is consistent with S(p) = ½p log p + O(p log log p).
- The negative excursions occur when p+1 (or 2p±1) has many small odd divisors. Example: p = 58013, where p+1 = 2·3²·11·293.
- Heuristically, the fluctuation is k·Σ_f (π/2f²) cot(πk/2f) plus higher "continued-fraction levels".
- Every absolute-value bound we tried exceeds the main term by a factor of log:
  - the level-2 remainder Σ|S(·,·)| grows like k log² k (measured: 0.96k, 2.6k, 5.4k, 8.9k at k = 10², 10³, 10⁴, 10⁵);
  - so do the row sums C(r) of the cotangent matrix.
- So positivity needs genuine sign cancellation, for example from Kloosterman-type bounds, as in the prior work. An effective version with a threshold of at most about 10⁷ is what remains to settle Conj 1.1 completely.

## 5. Computation
- `s_fast2.c` computes S(p) exactly by the reciprocity algorithm.
- It was cross-checked against brute force from the definition (`s_brute.c`) for all p < 3000, and against identity (b) for p ≤ 43.
- Results are in `data/`. See RESULTS below for the range completed and the minima.

## 6. Lean
`formal/Formal/Berndt/S.lean` contains:
- the FC definitions (commit 7efc6d1b) and the statement `Conjecture_1_1 : Prop`;
- `S_eq`, which rewrites ⌊(hj:ℚ)/k⌋₊ as hj/k;
- `conjecture_1_1_lt_40`, proved by `decide +kernel` (kernel reduction, no native_decide).

## RESULTS (computation, stopped early: prior work already covers p ≤ 6·10⁶)
Checked exactly by the reciprocity algorithm:
- **every** odd prime p ≤ 428251;
- additionally, 4256 primes in [1414214, 1474579].

Findings:
- S(p) > 0 for all of them.
- No failures of Conj 4.1 (S > p, p > 5), 4.2 (S > 2p, p > 233) or 4.3 (S > 3p, p > 3119).
- The minimum of S(p)/p − ½(log 2p + γ) over p > 1000 is −2.397, at p = 1446899.
- Output files: `data/S_part1.txt` and `data/S_part2.txt`.
