# Erdős #366 (with #364 and #137): exhaustive search of consecutive 3-full / powerful pairs to 10^31

**Result (computational, not refereed).** Let m ≤ 10^31 be 3-full. If m − 1 or m + 1 is powerful (2-full), then (m, m+1) is (8, 9) or (12167, 12168). In particular:

1. **#366** (`erdos_366`: ∃ n > 0, n 2-full and n+1 3-full): no solution with n + 1 ≤ 10^31.
2. **#366, reverse orientation** (n 3-full, n+1 2-full): the only solutions with n ≤ 10^31 are n = 8 and n = 12167.
3. **#366.weaker** (two consecutive 3-full numbers): none with both ≤ 10^31.
4. **By-products for #364 and #137.** There is no triple of consecutive powerful numbers ≤ 10^31 that contains a 3-full number. There is no k = 3 block n+1, n+2, n+3 ≤ 10^31 with a powerful product that contains a 3-full number. These are restricted statements: general triples need distance-2 powerful pairs, which this search does not enumerate.

The previous exhaustive frontier for all of these was 10^22, inherited from the OEIS A060355 b-file of consecutive powerful pairs. The most recent direct #366 search, GitHub `yoshio-yzoe/erdos-366-computations` (Nov 2026), reaches 10^18. See `STATUS_CHECK.md`.

## 1. Enumeration
Every 3-full m ≥ 1 has a unique representation m = a³ b⁴ c⁵ with b and c squarefree and gcd(b, c) = 1. For each prime, the exponent e ≥ 3 is written as 3i, 3i + 4 or 3i + 5 according to e mod 3. `src/search366.c` loops over the squarefree, coprime pairs (c, b) with K = b⁴c⁵ ≤ R. For each pair it takes every a with L < a³K ≤ R, using exact integer cube roots. All arithmetic is unsigned 128-bit.

The search runs over ranges (L, R]: whole decades up to 10^22, then ninths of each decade, [j·10^k, (j+1)·10^k]. Every completed range is appended to `results/main/progress.log` with its count of 3-full numbers, the number of neighbour tests, and the number of hits.

**Completeness check.** The cumulative count of 3-full numbers at every power of ten matches OEIS A362973 (the number of cubefull numbers ≤ 10^n) exactly, for every 10^k ≤ 10^31 (`src/summarize.py`). A362973 was computed independently. A dropped or duplicated block of m would almost certainly break this match.

## 2. Deciding "x is powerful" rigorously
For x = m ± 1, let P be an integer with P⁵ > x.

* **Lemma A (smooth part splits off).** Write x = s·r, where s is the P-smooth part of x. Then s and r are coprime, so x is powerful iff s and r both are.
* **Lemma B (cofactor criterion).** Suppose every prime factor of r is ≥ q ≥ 2 and r < q⁵. Then r is powerful iff r = 1, r is a square, or r is a cube.
  * Proof. A powerful r with such primes has q^{Ω(r)} ≤ r < q⁵, so Ω(r) ≤ 4. That leaves r = p², p³, p⁴ or p²p'². Conversely, every square and every cube is powerful.

Both lemmas are proved in Lean 4 + Mathlib, with standard axioms only: `formal/Formal/Erdos/E366.lean`, theorems `two_full_mul_iff` and `two_full_iff_of_rough`. They are stated with the formal-conjectures definition `Nat.Full`, copied verbatim, at commit 7efc6d1bc4e8a3ade51d63269ac108058fd6f3cc.

The program applies these lemmas along two code paths:

* **TD (trial division).** Used for (b, c) pairs with few values of a. The power of 2 is removed by counting trailing zeros. The code then divides by the odd primes p ≤ f = ⌊r^{1/5}⌋ and recomputes f whenever r shrinks. It rejects as soon as some p divides x exactly once. At the end every prime factor of r is > f, so r < (f+1)⁵, and Lemma B applies.
  * Divisibility uses the exact test p | y ⟺ y·p⁻¹ mod 2¹²⁸ ≤ ⌊(2¹²⁸−1)/p⌋.
* **SIEVE.** Used for pairs with many values of a; this covers about 95% of all m. Fix K and the range (L, R], and take P to be the least integer with P⁵ > R + 1.
  * An odd prime p ≤ P with p ∤ K divides a³K + δ iff a ≡ −δ·t·ωⁱ (mod p), where t³ ≡ K⁻¹ and ω is a primitive cube root of unity (when p ≡ 1 mod 3).
    * For p ≡ 2 (mod 3), t = K^{(p−2)/3}.
    * For p ≡ 1 (mod 3), t comes from an Adleman–Manders–Miller cube root.
    * For p = 3, t = K⁻¹.
    * Every computed root is checked by cubing.
  * This gives exactly 0, 1 or 3 residues, so the sieve sees every p ≤ P that divides x. At each sieve hit the code divides exactly and checks the quotient. Every exact division is also asserted (y·p == x).
  * A prime that divides x exactly once marks x as bad. The cofactor r of a surviving x has all its primes > P and r ≤ x < P⁵, so Lemma B applies.

**Why missed hits are ruled out.** A powerful x is never marked bad, because no prime divides it exactly once. Every prime p ≤ P that divides x is removed completely. So r satisfies Lemma B, and x is reported.

## 3. Cross-checks
| check | range | result |
|---|---|---|
| Cumulative 3-full counts vs OEIS A362973 | every 10^k ≤ 10^31 | all 32 values equal (100,053,270,534 3-full numbers ≤ 10^31; 200,106,541,067 neighbour tests) |
| TD-only run (no sieve) | (0, 10^22] | the same counts and the same hits (8 and 12167 only) |
| Sieve forced for every pair vs TD-only | (10^17, 10^18] and (0.999·10^28, 10^28] | identical *survivor counts* (x with no p ≤ P dividing exactly once): 767227 and 674444. These are computed by the sieve on one side and by plain `%` trial division on the other (`src/crosscheck.c`). |
| Sieve verdict vs TD verdict for every sieved x | same two ranges (6.46M x in the second) | 0 mismatches |
| Independent Python (DFS over prime powers p^e, e ≥ 3, plus sympy `factorint`) | (0, 10^14] | the same 3-full counts; hits 8 and 12167 only (`results/indep_check_1e14.txt`) |
| `powerful_td` on 3000 constructed numbers 10^18 to 10^33 | including p²q³ with p, q > x^{1/6}, the hardest case for Lemma B | 0 mismatches; it also counts 6553 powerful numbers ≤ 10^7 (A118896) |
| Known pairs from A060355 with a 3-full member, < 10^22 | | exactly 8 and 12167, both recovered |

## 4. Reproduce
```
clang -O3 -march=native -o src/search366 src/search366.c -lpthread
./src/search366 31 3 results/main --fine 22        # resumable; ranges (L,R] appended to progress.log
python3 src/summarize.py results/main              # contiguity, A362973 comparison, hit re-verification
clang -O3 -o src/crosscheck src/crosscheck.c -lpthread
./src/crosscheck 28 3 DIR --range 9990000000000000000000000000 10000000000000000000000000000 --sieve-min 1
./src/crosscheck 28 3 DIR2 --range ... --td-only   # compare surv= and mismatch=0
```
`src/search366_mainrun.c` is a frozen copy of `src/search366.c`; the two are byte-identical, and this is the source of the binary that produced `results/main` and `results/td22`. `src/crosscheck.c` is that source plus the `surv` and `mismatch` diagnostics. Wall time was about 7 hours (25,181 s summed over ranges) on 3 threads of an Apple-silicon laptop that was shared with other jobs.

## 5. What this is and is not
* It is a bounded verification. It extends the exhaustive range for #366 (both orientations) and #366.weaker by about a factor of 10^9 beyond the 10^22 implied by A060355.
* A heuristic predicts about 10·M^{−1/6} solutions above M. That is about 10⁻⁴ at M = 10^30, and less still at M = 10^31. So a negative result was expected, and its value is modest: it is evidence, not a proof.
* The certificate is the code plus the logs plus the cross-checks. It is not kernel-checked. Lean covers only the two lemmas that make the per-number test rigorous, plus the known pairs (8, 9) and (12167, 12168).
* No witness was found, so the formal-conjectures statements `erdos_366` and `erdos_366.variants.weaker` remain unproved.
* For #364 and #137 the statement is restricted to windows that contain a 3-full number. The general rigorous frontier for #364 stays at 10^22. The 7.38·10^28 figure on the site rests on a table that is conjectured complete, not proved.
