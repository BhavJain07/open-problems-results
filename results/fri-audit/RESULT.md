# FRI / STIR / WHIR conjecture-dependence audit (status 2026-12-08)

## TL;DR

- **What was refuted (Nov 2025).** The *general, up-to-capacity* proximity-gap conjectures were refuted: BCIKS correlated agreement, WHIR mutual correlated agreement, and DEEP-FRI list decodability up to 1−ρ.
  - Crites–Stewart, [ePrint 2025/2046](https://eprint.iacr.org/2025/2046).
  - Diamond–Gruen, [ePrint 2025/2010](https://eprint.iacr.org/2025/2010).
  - Ben-Sasson–Carmon–Haböck–Kopparty–Saraf (BCHKS25), [ePrint 2025/2055](https://eprint.iacr.org/2025/2055).
- **What was *not* refuted.** No paper refutes the specific "ethSTARK Toy Problem" security count (`bits = queries·log2(blowup) + PoW`) for the concrete smooth-domain codes that deployed systems use. That count is now an **open conjecture whose general justification is false**.
  - Crites–Stewart's corrected conjecture stops at list-decoding capacity. Under it, the same parameters lose about 2–3 bits.
- **Proven bounds.** The best proven bounds are BCHKS25, which improves both the unique-decoding and the Johnson regime. Under them, the deployed configurations that still use the Toy-Problem count certify **33–67 bits** instead of the claimed **95–100**.
  - The limiting term is always the query phase, so this conclusion does not depend on unknown trace sizes or on terms I omitted.
- **Who moved and who didn't.** The Ethereum-Foundation-driven zkVMs moved to provable parameters after Nov 2025: SP1, OpenVM, ZisK, Pico, Venus, zkDTVM, Ziren, and Plonky3's new `security` crate. **StarkWare (Stwo / Stone / Starknet SHARP L1 verifiers), RISC Zero, Miden, Plonky2 (and Lighter, which reuses its config), ZKsync Boojum and ZKsync Airbender** did not. All of them still state their security under the Toy-Problem conjecture.
  - To be fair to them, most label it "conjectured". The finding is the size of the gap to what is *proven*, plus the small revised-conjecture shortfall for the "96"/"100" headline numbers.
- **Prior art you must know before publishing anything.**
  - [ethereum/soundcalc](https://github.com/ethereum/soundcalc) (EF, Python) already computes proven UDR/JBR bits for 12 zkVM configs.
  - [symbolicsoft/soundcalc-lean](https://github.com/symbolicsoft/soundcalc-lean) (created 2026-06, last pushed 2026-08 to 2026-12) already re-states soundcalc in Lean 4. It checks every cell with `decide +kernel` and proves sqrt enclosures and monotonicity.
  - So the "Lean-checked calculator" is **not novel**. What is not covered by either is: StarkWare (Stwo, Stone, SHARP), Plonky2/Starky/Lighter, Boojum, the *current* Miden preset, RISC Zero at po2 = 24, the claimed-vs-proven framing, and the CS25-revised-conjecture column.
- **Disclosure.** Nobody was contacted and no issues were opened. Responsible disclosure is the user's decision.

## 1. Theory: what is refuted and what is proven

### Refuted (general form)

| Conjecture | Source of conjecture | Refuted by | Regime of the counterexample |
|---|---|---|---|
| Correlated agreement up to capacity (δ ≤ 1−ρ−η, error poly(n)/(η^c\|F\|)) | BCIKS20 Conj. 8.4 / BCI+23 | CS25 Thm 1 / Cor 1; DG25; BCHKS25 Thm 1.6 and §6 | CS25: beyond list-decoding capacity, i.e. H_q(δ) > 1−ρ. Their explicit example is q ≥ 2n, n ≥ 2+8 log2 q, δ = 1/2, ρ ≈ 1/2, with ≥ (q−1)/2 bad points on a line. BCHKS25: for every τ there are RS codes (char 2) with δ = 1−2^−(τ+2) where n^τ-bounded gaps fail; gaps at or beyond the Johnson radius can need n^{2−o(1)} exceptions (δ = 15/16). DG25 refutes the version polynomial in 1/η for all τ. |
| Mutual correlated agreement up to capacity | WHIR (ACFY25) | CS25 | Same as above. Also Gao–Yang–Xu–Kan, [arXiv 2607.10572](https://arxiv.org/abs/2607.10572), gives explicit MCA lower bounds from list-decoding counterexamples. |
| RS list decodability up to capacity with list size (n/η)^C | DEEP-FRI Conj. 2.3 | CS25 (from existing literature) | Codes with LDR < capacity are known, e.g. BSKR06 families. |
| ethSTARK "Toy Problem" best attack 1/q + ρ^t | ethSTARK doc v1.2 | **Not refuted for deployed codes.** BCHKS25 §8.3 gives a better attack, 1/(2n) + (1−γ_q)^t with γ_q the list-decoding radius for list size q. It only matters for codes whose LDR is below capacity, and that is unknown for smooth subgroups of BabyBear, KoalaBear, M31, Goldilocks and Stark252. | — |

CS25's **revised conjectures** replace δ ≤ 1−ρ−η with H_q(δ) ≤ 1−ρ−η. Since H_q(δ) ≤ δ + 1/log2 q, this costs at most 1/log2|F| of proximity. For deployed parameters that means only a few bits; zkSecurity's survey estimates about 2–3% more queries. The capacity regime ("CBR") was removed from soundcalc on 2025-11-17 for this reason.

### Proven (what the calculator uses)

- **UDR.**
  - The improved bound is BCHKS25 Cor 1.4 / Thm 4.1. For θ ∈ [δ/3, δ/2 − 3/(δn)] and δ ≥ 3√2/√n, the line error is (θn+1)/|F| and the error for a degree-M curve is M(θn+1)/|F|.
  - Otherwise BCIKS20 Thm 4.1 applies: line n/|F|, curve Mn/|F|.
  - The per-query error is 1−θ ≈ (1+ρ)/2.
- **JBR.**
  - BCHKS25 Thm 1.5 / Thm 4.2: θ = 1−√ρ−η and m = max(⌈√ρ/(2η)⌉, 3). The "2" is missing from the statement of Thm 4.2; EF soundcalc notes this is a typo confirmed by the authors.
  - Error: [ (2(m+½)^5 + 3(m+½)θρ)/(3ρ^{3/2}) · n + (m+½)/√ρ ] / |F|.
  - Johnson list size ≤ 1/(2η√ρ).
  - Thm 4.6 gives *mutual/list* correlated agreement up to Johnson with the same bound, which is what WHIR needs. BCHKS25 credits the proof to Haböck (personal communication), so treat it as less battle-tested.
  - The per-query error is > √ρ for *any* Johnson-regime argument. This gives the "Johnson ceiling" column: no proof technique up to the Johnson radius can certify more.
- **Old JBR.** BCIKS20 Thm 5.1 with the (m+½)^7 n^2/(3ρ^{3/2}|F|) bound is kept for comparison. Winterfell's estimator still uses it.
- **Protocol composition.**
  - FRI follows ethSTARK / Ha22 and the soundcalc decomposition: batching, one error per commit round (curve error with M = arity−1 on the folded code), and query error (1−θ)^s·2^−g.
  - DEEP-ALI terms (Ha22 Thm 8) are optional.
  - STIR follows ACFY24 Lemma 5.4. WHIR follows ACFY25 Thm 5.2, as decomposed in soundcalc.
  - Totals are reported both as round-by-round minimum (soundcalc's convention) and as the union bound (sum).

## 2. Calculator

- **Lean.** [`lean/Formal/FRIAudit/Calc.lean`](../../formal/Formal/FRIAudit/Calc.lean) is computable and uses exact ℚ.
  - Regimes: `udr n0` (one global θ₀), `jbr η`, `jbrDefault` (soundcalc's gap), `jbr20 η`.
  - Configurations: `FRIConfig`, `STIRConfig`, `WHIRConfig`.
  - Extra counts: `conjBits` (Toy Problem), `ldcQueryBits` (CS25 revised conjecture, query term), `johnsonCeilingBits`.
  - Proved lemmas:
    - `sqrtLB_le` and `le_sqrtUB`: the rational enclosures bracket `Real.sqrt (2^-b)`.
    - `le_secBits_iff`: `k ≤ secBits ε ↔ ε ≤ 2^-k`.
    - Union-bound and grinding monotonicity.
  - Every irrational quantity is rounded in the conservative direction, so each error is an upper bound on the published formula.
- **Lean table.** [`lean/Formal/FRIAudit/Table.lean`](../../formal/Formal/FRIAudit/Table.lean) contains 94 theorems, one per table cell, each closed by `decide +kernel`.
  - 13 deployed FRI configs × 7 cells, plus one ZisK STIR config and one WHIR config.
  - Axioms are only `propext`, `Classical.choice` and `Quot.sound`. There is no `native_decide`.
  - It checks in about 30 s on 1 core with `lake env lean`. Two `.olean` files were emitted with `lean -o` (no `lake build`).
  - Neither file is added to `Formal.lean`.
- **Python reference.** [`calc/fricalc.py`](calc/fricalc.py) uses exact `Fraction`s and mirrors the Lean code term by term.
  - [`calc/gen_lean.py`](calc/gen_lean.py) generates Table.lean from it. Any Lean/Python disagreement makes `decide` fail; none did.
- **Cross-check against EF soundcalc.** [`calc/crosscheck_soundcalc.py`](calc/crosscheck_soundcalc.py) was run against HEAD `aa65454` (2026-11-16).
  - It covered 256 circuit×regime rows: FRI, STIR and WHIR, UDR and JBR, across SP1, OpenVM 1.5/2, Pico, ZisK, Venus, zkDTVM, Airbender and the dummy STIR/WHIR configs.
  - **Total PCS bits agree on 256/256 rows.** 57 of 2343 individual cells differ by ≤ 2 bits, all due to my stricter UDR radius (see caveat 3).
  - soundcalc's own Miden and RISC0 configs no longer load at HEAD (`KeyError: num_constraints`), so their published reports are stale.
- **Other independent agreement.**
  - Miden's in-repo test (`security_proven.rs`) says the deployed preset is "57-bit" proven. Mine gives 57 (JBR).
  - soundcalc gives Airbender 64/67. Mine gives 64/67.
  - soundcalc gives RISC0 33/48 at po2 = 21. Mine gives 33/49 at po2 = 20 and 33/49 at po2 = 24.

## 3. The table

How to read the columns:
- **Proven** = Lean-checked bits under BCHKS25, for the FRI-level terms only: max of UDR and the best JBR over a grid of η values, round-by-round minimum. Union-bound totals are within 1 bit.
- In every row below the binding term is the **query phase**. All other FRI terms are ≥ 90 bits.
  - Omitted STARK terms (ALI/DEEP/lookups) can only lower the total, so these numbers are *upper bounds* on what the full protocol provably has.
  - They are also *lower bounds* on what the FRI terms certify.
- **CS25-rev** = query-phase bits under Crites–Stewart's revised conjecture (open). **Ceiling** = the best any Johnson-regime argument could give.

| System | Parameters (source) | Claimed bits (regime) | Toy count | CS25-rev (open) | Proven UDR / JBR | Johnson ceiling | Conjecture dependence | Post-Nov-2025 status |
|---|---|---|---|---|---|---|---|---|
| **Stwo / stwo-cairo prod** (Starknet SHARP) | QM31 (≈2^124), ρ=1/2, 70 queries, PoW 26, fold 2, last layer deg 1 ([prover.rs#L405-L433](https://github.com/starkware-libs/stwo-cairo/blob/2b1fb4ded5496fb2db4e8261cd5ee5ef6b710839/crates/prover/src/prover.rs#L405-L433)); Cairo verifier `SECURITY_BITS = 96` ([lib.cairo#L90](https://github.com/starkware-libs/stwo-cairo/blob/2b1fb4ded5496fb2db4e8261cd5ee5ef6b710839/stwo_cairo_verifier/crates/cairo_air/src/lib.cairo#L90)) | 96 ("conjectured soundness", README) | 96 | **94** | 55 / **60** | 61 | Toy conjecture (open; general form refuted). Below its own 96 even under CS25-rev. | **No change** found |
| Stwo multiverifier circuit | QM31, ρ=1/8, 23 queries, PoW 27, fold 16 ([multiverifier_consts.cairo#L7-L22](https://github.com/starkware-libs/stwo-cairo/blob/2b1fb4ded5496fb2db4e8261cd5ee5ef6b710839/stwo_cairo_verifier/crates/circuit_air/src/multiverifier_consts.cairo#L7-L22)) | 96 | 96 | **93** | 46 / **61** | 61 | Toy | No change |
| **Stone / SHARP L1 verifiers** | Stark252, rule `nQueries·logBlowup + PoW ≥ 96`, PoW ≥ 30 ([StarkVerifier.sol#L105-L153](https://github.com/starkware-libs/starkex-contracts/blob/f3b250690c5d927a6e398e9c1735d9193a643034/evm-verifier/solidity/contracts/StarkVerifier.sol#L105-L153); deployed args via [L2BEAT discovered.json](https://github.com/l2beat/l2beat/blob/d8c0e01c7d0bceb14460e94667af1195a1a4d4bc/packages/config/src/projects/shared-sharp-verifier/discovered.json)). Rows: e2e example 18 queries, blowup 16, PoW 24 ([cpu_air_params.json](https://github.com/starkware-libs/stone-prover/blob/1414a545e4fb38a85391289abe91dd4467d268e1/e2e_test/CairoZero/cpu_air_params.json#L1-L17)); and the verifier floor 17 queries, blowup 16, PoW 30 | 96 (on-chain check) | 96 / 98 | 94 / 96 | 40 / **59**; floor 45 / **63** | 60 / 64 | **The on-chain check is the Toy formula itself** | New `_2026_13` verifier set, still 96/30 |
| **Plonky2** `standard_recursion_config`; **Lighter** reuses it | GL^2, ρ=1/8, 28 queries, PoW 16, arity 16 ([circuit_data.rs#L101-L119](https://github.com/0xPolygonZero/plonky2/blob/5d9da5a65bbcba2c66eb29c035090eb2e9ccb05f/plonky2/src/plonk/circuit_data.rs#L101-L119); [lighter config.rs#L69-L84](https://github.com/elliottech/lighter-prover/blob/f323a76b95004f6aa41b2a28af525036393c3537/circuit/src/types/config.rs#L69-L84)) | 100 | 100 | **97** | 39 / **57** | 58 | Toy | Plonky2 archived 2025-07; Lighter unchanged |
| Starky `standard_fast_config` | GL^2, ρ=1/2, 84 queries, PoW 16 ([config.rs#L50-L64](https://github.com/0xPolygonZero/plonky2/blob/5d9da5a65bbcba2c66eb29c035090eb2e9ccb05f/starky/src/config.rs#L50-L64)) | ~100 "conjectured" | 100 | 98 | 50 / **57** | 58 | Toy | Archived |
| **RISC Zero** rv32im | BB^4, ρ=1/4, 50 queries, fold 16, no FRI grinding, po2 ≤ 24 ([lib.rs#L35-L54](https://github.com/risc0/risc0/blob/6b4b78dca096e7689b38faebec56f19c48afdf29/risc0/zkp/src/lib.rs#L35-L54); [soundness.rs#L15-L35](https://github.com/risc0/risc0/blob/6b4b78dca096e7689b38faebec56f19c48afdf29/risc0/zkp/src/prove/soundness.rs#L15-L35)) | 97 at po2 20, 95 at po2 24 ("Toy Problem Conjecture") | 100 | 97 | 33 / **49** (both po2) | 50 | Toy (explicitly stated) | **No change** since 2024-09 |
| **Miden VM** (current) | GL^2, ρ=1/8, 27 queries, query PoW 17, fold PoW 4, arity 4 ([config.rs#L12-L43](https://github.com/0xMiden/miden-vm/blob/4c47df226d69f220163205ffdb802a5be03dbba6/crates/air/generated/src/vm/config.rs#L12-L43)) | 96 ("conjectured") | 98 | **95** | 39 / **57** | 57 | Toy. The repo's own test says 57 proven ([security_proven.rs#L50-L56](https://github.com/0xMiden/miden-vm/blob/4c47df226d69f220163205ffdb802a5be03dbba6/crates/lib/core/tests/stark/security_proven.rs#L50-L56)) | No change; proven gap acknowledged in its own tests |
| **ZKsync Airbender** | M31^4, ρ=1/2, 87 queries, query PoW 28, fold PoW 5, folds [16,16,16,8,8], trace 2^24 ([pow_config_worst_constants.rs](https://github.com/matter-labs/zksync-airbender/blob/0decdcdb515e3db01178bf20aac20c18ea6168e2/verifier_common/src/pow_config_worst_constants.rs#L1-L50)) | 100 (Toy + 20% margin) | 115 | 112 | 64 / **67** | 71 | Toy. The margin keeps it ≥ 100 under CS25-rev | Config regenerated 2026-02, still Toy |
| **ZKsync Era Boojum** | GL^2, ρ=1/2, PoW 0, target 100 ([circuit_definitions lib.rs#L12-L52](https://github.com/matter-labs/zksync-protocol/blob/2a2ecb3bfcccc46758826d3b0d11933b95e511be/protocol/crates/circuit_definitions/src/lib.rs#L12-L52)); **100 queries assumed (UNVERIFIED)** | 100 (L1: 80) | 100 | 97 | 41 / **49** | 50 | Toy | v34 (2026-11-10) adds an `extra_fri_queries` flag; **off for EraVM** |
| Plonky3 `new_benchmark` preset | BB^4, ρ=1/2, 100 queries, PoW 16 ([config.rs#L102-L104, L155-L231](https://github.com/Plonky3/Plonky3/blob/0d803737b681774186cd283b1fd2d8e493655c82/fri/src/config.rs#L102-L104)) | 116 (`conjectured_soundness_bits`) | 116 | 113 | 57 / **65** | 66 | Library preset; users choose | New `p3-security` crate (2026-07, v0.8.0 2026-09) does UDR/LDR |
| SP1 Hypercube core | KB^4, ρ=1/4, 124 queries, PoW 16 (Jagged + Basefold) ([fri_params.rs](https://github.com/succinctlabs/sp1/blob/2ff177d60023b0019385772eaef968957bd39ef7/crates/primitives/src/fri_params.rs#L1-L59)) | 100 provable UDR | — | — | **100** / 89 (my FRI approximation of Basefold); soundcalc 100 | — | None (proven UDR) | **Updated** 2025-11-05 / 2025-12-02 |
| OpenVM 2.0 | BB^4, SWIRL + WHIR ([stark-sdk config](https://github.com/openvm-org/stark-backend/blob/a6b4761ad9a098f3a166740d22ad60b96400cd65/crates/stark-sdk/src/config/mod.rs#L24-L44)) | 100 proven RBR | — | — | soundcalc 100 (my WHIR re-computation agrees on all PCS rows) | — | None, beyond BCHKS25 Thm 4.6 (MCA, m=2) for internal layers | **Updated** (v1.5 2026-03, v2.0 2026-07) |
| Pico 3.1.1 | KB^5, SWIRL + WHIR ([soundness README](https://github.com/brevis-network/pico/blob/fcfa504624657d0c417c43f1233d5d891f293ff9/docs/soundness/README.md)) | 128 provable RBR | — | — | soundcalc 128 (PCS rows agree) | — | Same as OpenVM 2.0 | **Updated** 2026-11 |
| ZisK 1.4.0-alpha | GL^3, FRI + STIR, JBR ([security.js#L4](https://github.com/0xPolygonHermez/pil2-proofman-js/blob/ccc489f51e4f3f881dd99e6ffa251700df13f3d2/src/setup/security.js#L4)) | 128 JBR | — | — | soundcalc 128; STIR Final_Compressed 128 (Lean-checked) | — | None (proven JBR) | **Updated** 2025-12 |
| Venus 0.1.6 / zkDTVM 0.8.0 / Ziren | per soundcalc / [Ziren jagged.rs](https://github.com/ProjectZKM/Ziren/blob/36b5efeb7315fd4d78be2730930cdf4656581925/crates/pcs/src/whir/jagged.rs#L100-L228) | 128 provable | — | — | soundcalc 128 (Venus, zkDTVM; PCS rows agree) | — | None | New |
| Binius64 | GF(2^128) FRI-Binius, queries sized for UDR ([common.rs#L447-L460](https://github.com/binius-zk/binius64/blob/487127b4af96f5d0c0bf2c960fcd0c706ef13b11/crates/iop/src/fri/common.rs#L447-L460)) | 96 (UDR, query phase) | — | — | not recomputed (config-dependent) | — | None claimed | — |
| Winterfell | user-configured; ethSTARK Eq. 19 estimator plus proven UDR/LDR using the old BCIKS20 n² bound ([security.rs](https://github.com/facebook/winterfell/blob/2f78ee9bf667a561bdfcdfa68668d0f9b18b8315/air/src/proof/security.rs#L26-L48)) | user | — | — | — | — | Estimator not updated to BCHKS25 | No release since 2025-07 |

What it would cost to make the claims provable: the query count roughly doubles in the Johnson regime, and is larger still in UDR. For example, SP1 went from about 50 to 124 queries at ρ=1/4. zkSecurity's estimate is about 2× proof size and verifier time. Rough query counts needed to make the headline provable in JBR (query term only, gap η = 1% of √ρ, same PoW): Stwo prod 70→~145; RISC Zero 50→~99; Plonky2/Lighter 28→~57; Miden 27→~54; Boojum 100→~206.

## 4. Findings (flagged)

1. **Starknet (Stwo prod and the Stwo multiverifier; Stone L1 verifiers).**
   - The claimed 96 bits rest entirely on the Toy-Problem count. The Solidity verifier hard-codes that formula as its security check.
   - BCHKS25 proves about **60 bits** at the FRI level. The best possible Johnson argument is about 61–64.
   - Under Crites–Stewart's *corrected* conjecture, the same parameters give **93–94 bits, below the stated 96**. So even the conjectural headline depends on the now-false up-to-capacity form.
   - I found no post-Nov-2025 parameter change. StarkWare does label the number "conjectured", and Ben-Sasson, Carmon and Haböck co-authored BCHKS25, so StarkWare is clearly aware of this.
2. **RISC Zero.** It claims 97 (po2 20) and 95 (po2 24) under the Toy Problem Conjecture, explicitly. Proven is 33 (UDR) / 49 (JBR). There have been no parameter changes since 2024-09. This is the largest gap among actively deployed systems.
3. **Plonky2-based production systems, notably Lighter.** They claim 100. Proven is 57. CS25-rev gives 97. Plonky2 itself is archived, so downstream users inherit the config unchanged.
4. **ZKsync.**
   - Boojum (EraVM) claims 100; proven is about 49, assuming 100 queries, which is unverified. The new `extra_fri_queries` option is off for EraVM.
   - Airbender claims 100; proven is 64/67. It keeps ≥ 100 under CS25-rev thanks to its 20% margin.
5. **Miden.** It claims 96 conjectured; proven is 57. Its own test suite already records 57. CS25-rev gives 95.

None of these is a demonstrated attack. The refuted conjectures concern codes and radii very close to capacity, and no attack is known for the deployed smooth-domain codes. The precise statement is that the advertised numbers are not backed by any proof, and that their general conjectural justification is false. Disclosure decisions are left to the user. Nothing was filed.

## 5. Caveats

1. **Theorem statements are trusted, not formalized.** BCHKS25 Thm 4.6 (MCA up to Johnson) is attributed to personal communication with Haböck. The Thm 4.2 factor-2 typo is resolved per soundcalc's note. A coding-theory expert should check the imported hypotheses.
2. **FRI-level only for non-soundcalc systems.** ALI/DEEP/lookup terms, Fiat–Shamir/BCS compilation, QROM and hash collision terms are omitted. Because the query term binds everywhere, the "Proven" column is an *upper bound* on the provable security of the full protocol. Round-by-round minimum is soundcalc's convention; the union-bound totals in Table.lean differ by ≤ 1 bit.
3. **UDR radius.** I use one global θ₀ = δ/2 − 3/(δn₀), which is inside BCHKS25 Cor 1.4's range. Smaller folded codes fall back to BCIKS20 Thm 4.1. soundcalc uses θ = (1−ρ)/2 per code, which is at the boundary and outside Cor 1.4's stated range. The difference is ≤ 2 bits per cell and 0 on totals.
4. **Assumed trace sizes.** Stwo and Stone use 2^24, Plonky2/Starky/Boojum 2^20, Miden 2^20, P3 2^22. Only non-binding terms depend on these. Stone's production SHARP query count and blowup were not found; the table shows the e2e example and the on-chain floor. Boojum's query count of 100 is UNVERIFIED.
5. **SP1 is approximated.** I modelled SP1's Basefold as univariate FRI. That row is only a sanity check; use soundcalc's 100.
6. **CS25-rev column.** It uses H_q(δ) ≤ δ + 1/log2 q, with q the challenge/extension field and η → 0. It is an optimistic, open-conjecture figure for the query term only.
7. **Vendor framing.** StarkWare, RISC Zero, Miden, Plonky2 and Starky all explicitly say "conjectured". The finding is the proven/conjectured gap and the lack of updates, not hidden assumptions.
8. **Novelty.** soundcalc and soundcalc-lean already cover the EF zkVMs, including in Lean. This work's new content is the non-EF systems and the claimed-vs-proven / revised-conjecture columns.
9. **Paper access.** The ePrint PDFs (2025/2046, 2025/2010, 2026/1367) were blocked by Cloudflare. The CS25 details come from the ePrint abstract page, a HackMD summary, and BCHKS25's and arXiv 2607.10572's descriptions of it. Re-read CS25 directly before publishing.

## Files

- `RESULT.md` (this file); `deployments_raw.md` (raw parameter collection with all permalinks)
- `calc/fricalc.py` (Python reference); `calc/deployments.py` (table); `calc/gen_lean.py` (generates the Lean table); `calc/crosscheck_soundcalc.py`
- `lean/Formal/FRIAudit/Calc.lean`, `lean/Formal/FRIAudit/Table.lean`
- Reproduce:
  - `cd formal && lake env lean Formal/FRIAudit/Table.lean` (needs Calc.olean: `lake env lean -o .lake/build/lib/lean/Formal/FRIAudit/Calc.olean Formal/FRIAudit/Calc.lean`)
  - `python crosscheck_soundcalc.py <soundcalc checkout>` (needs the `toml` package)
