# Deployed FRI / STIR / WHIR soundness parameters (raw findings, 2026-12-08)

How this was collected: GitHub API reads of each repo's default branch HEAD on 2026-12-08, plus a shallow clone of ethereum/soundcalc at `aa654545cf8ce168d08a585a0e05876580e8bb21` (2026-11-16) in /tmp/fri-audit-src/soundcalc. All permalinks are pinned to the commit SHA shown.
Regime legend:
- **Toy/ethSTARK** means `bits = n_q * log2(blowup) + PoW`. This is the ethSTARK "Toy Problem" conjecture (ePrint 2021/582, Eq. (19) per Winterfell's comment). It sits close to the capacity-regime conjecture that CS25 (ePrint 2025/2046) and DG25 (ePrint 2025/2010) attacked.
- **UDR** is the proven unique-decoding regime (BCHKS25, ePrint 2025/2055, Cor. 1.4 / Thm 1.3).
- **JBR/LDR** is the proven Johnson / list-decoding regime (BCHKS25 Thm 4.2; DKT26 = ePrint 2026/2056 in Plonky3).
- "UNVERIFIED" marks values I could not check against code.

## Summary table

| System | Field (challenge) | PCS | log blowup (rho) | queries | fold arity / final | PoW (commit / query / other) | Hash | Claimed bits & regime | Proven bits (source) | max log n | Post-Nov-2025 change? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| StarkWare Stone / SHARP L1 verifier | Stark252 (p=2^251+17·2^192+1), no extension | FRI | e2e example: log_n_cosets=4 (rho=1/16). Production SHARP prover params UNVERIFIED | e2e example: 18 | fri_step_list [0,4,3], last layer deg 64 | e2e: 24. On-chain verifier requires PoW >= 30 | Keccak/Pedersen (Stone) | On-chain: `nQueries*logBlowup + PoW >= numSecurityBits = 96`, minPoW = 30 (Toy/ethSTARK). Older CpuFrilessVerifiers: 80/0 | none published | UNVERIFIED | New verifier set "…_2026_13" deployed in 2026 (still 96/30) |
| Stwo (stwo-cairo default prod) | M31 (QM31 = M31^4, ~124 bits) | Circle FRI | 1 (rho=1/2) | 70 | fold_step 1 (arity 2), last layer deg 1 (log 0) | pow_bits 26; interaction (LogUp) PoW 24 | Blake2s (Poseidon252 for L1) | "96 bits of conjectured soundness" = 26 + 1·70 (Toy) | none published | UNVERIFIED | No param change. fold_step added Apr 2026 |
| Stwo multiverifier circuit | QM31 | Circle FRI | 3 | 23 | fold_step 4 (arity 16) | 27; interaction 20 | Blake2s | 96 = 27 + 3·23 (Toy) | none | – | new 2026 code |
| Stwo library default | QM31 | Circle FRI | 1 | 3 | arity 2 | 10 | – | 13 bits (test default) | – | – | – |
| Plonky2 standard_recursion_config (repo archived) | Goldilocks^2 | FRI | 3 | 28 | arity 16 (ConstantArityBits(4,5)), final poly len 2^5 | 16 | Poseidon-Goldilocks | `security_bits: 100` (28·3+16, Toy) | none | – | Repo archived 2025-07; no change |
| Starky standard_fast_config | Goldilocks^2 | FRI | 1 | 84 | arity 16 | 16 | – | "~100 bit conjectured" | – | – | no |
| Lighter (elliottech/lighter-prover; Plonky2 fork) | Goldilocks^2 | FRI | 3 | 28 | arity 16 | 16 | Poseidon | security_bits 100 (Toy). p3 ECDSA STARK: rate_bits 2, 42 queries + 16 PoW | none | – | UNVERIFIED |
| Plonky3 FriParameters::new_benchmark | BabyBear/KoalaBear^4 typical (user-chosen) | FRI | 1 | 100 | max_log_arity 1, final poly 1 | batch 0 / commit 0 / query 16 | user | `conjectured_soundness_bits = log_blowup*num_queries + query_pow` = 116 (Toy) | New `p3-security` crate does UDR/LDR (BCHKS25, DKT26) | – | YES: p3-security crate (first commit 2026-07-08, v0.8.0 2026-09-23). Adds batch_proof_of_work_bits and proven-budget enforcement |
| RISC Zero (rv32im + recursion) | BabyBear^4 | FRI | 2 (INV_RATE 4) | 50 | FRI_FOLD 16, FRI_MIN_DEGREE 256 | none in FRI (soundcalc: 0) | SHA-256 / Poseidon2 | "96 bits" (rv32im), 99 (recursion). Assumes Toy Problem Conjecture. soundness.rs: "97 bits conjectured" at 2^20 segment, 95 at 2^24 | soundcalc (Sept-2024 params): UDR 33, JBR 48 | MAX_CYCLES_PO2 = 24 | No (lib.rs last param change 2024-09; 3.0.5 release Feb 2026) |
| SP1 Hypercube v6.x | KoalaBear^4 | Jagged PCS + Basefold (multilinear FRI) | core/recursion 2; shrink/wrap 3 | core 124; shrink/wrap 94 | arity 2, early stop deg 4 | query 16 (core), 22 (shrink/wrap); batching 5; lookup 12 | Poseidon2 KoalaBear, 248-bit digest | **100 bits provable UDR** (`SP1_TARGET_BITS_OF_SECURITY = 100`) | soundcalc: 100 (UDR) | trace 2^22 (core) | YES: PR #924 (2025-11-05) "100 bits of provable security for core, compress"; #974 (2025-12-02) provable shrink+wrap |
| Miden VM (current `next`) | Goldilocks^2 | FRI (lifted STARK) | 3 | 27 | arity 4, final deg 128 (log 7) | folding 4 / DEEP 12 / query 17 | Eidos (new) | "exactly 96 conjectured bits" for the query round (27·3+17, Toy) | Repo's own test: **57 bits proven (LDR)** at height 2^20. soundcalc (older 96-bit preset): UDR 38 / JBR 55 | test uses 2^20 | Ongoing refactor; preset is still 96-bit conjectured |
| Winterfell | user (f64/f128) | FRI | user | <=255 | 2..16 | <=32 | user | ConjecturedSecurity per ethSTARK Eq. 19; ProvenSecurity UDR/LDR (Ha22-based) | – | – | No (last release v0.13.1, 2025-07-19) |
| zkSync Airbender | M31^4 (124-bit challenge) | FRI | 1 (rho=1/2) | 87 (100-bit cfg); 63 (80-bit cfg) | folding [16,16,16,8,8], early stop 128 | query 28; folding 5 each; DEEP 12; quotient-z 6; lookup 5; memory 8 | Blake2s (256) | "100 security bits". Queries = ceil((100−28)/1)·1.2 = 87 (Toy + 20% margin) | soundcalc: **UDR 64 / JBR 67** | 2^24 | 100-bit config + worst-case constants; config generator dated 2026-02-24 |
| zkSync Era Boojum (zksync-protocol v34) | Goldilocks^2 | FRI | 1 (lde factor 2) | derived from security_level 100 / log2(lde) ≈ 100 (count UNVERIFIED) | default folding schedule | pow_bits 0 | Poseidon2-Goldilocks | SECURITY_BITS_TARGET 100 (Toy); L1_SECURITY_BITS 80 | none | – | v34 (2026-11-10) adds `extra_fri_queries` flag; EraVM keeps it false. zkos-wrapper sets it true |
| OpenVM 2.0 (stark-backend v2) | BabyBear^4 | SWIRL + WHIR (k=4) | app 1, leaf 2, internal 3, root 4, hook 2 | app [193,88,81,81] | k_whir 4, max final poly 2^10 | WHIR query 20; folding 5; mu 15; LogUp 18 | Poseidon2 BabyBear | "100-bits of proven round-by-round (RBR) security". App/leaf use UDR, internal uses list decoding m=2 | soundcalc: 100 (mixed) | app max log stacked height 24 | YES: v1.5 (Mar 2026) moved to provable params; v2.0 (Jul 2026) SWIRL/WHIR |
| OpenVM 1.5 (legacy FRI) | BabyBear^4 | FRI | app/leaf 1, internal 2 | 193 / 193 / 118 | arity 2 | batching 20 / query 20 / DEEP 5 | Poseidon2 | 100 proven UDR | soundcalc: UDR 100 / JBR 79 | 2^23 | YES (2026-03) |
| ZisK 1.4.0-alpha | Goldilocks^3 | FRI (basic + recursive), STIR (Final_Compressed) | Main: 1. Recursive2: 2. Final: 4. Final_Compressed STIR: 5 | Main 212; Final 51; STIR [41,26,22] | Main [32,16,16,16], final deg 64 | query 24 (Main), 27 (Final); STIR queries [27,26,23] | Poseidon2-Goldilocks | 128-bit target, JBR (pil2 `DEFAULT_TARGET_SECURITY_BITS = 128`) | soundcalc: **128 (JBR)**; UDR min 44 on one circuit, 111 for most | Main 2^22 | YES: pil2-proofman-js security.js rewritten 2025-12-12..17 ("Dynamic security setting", "Fix proximity gap calculator") |
| Pico 3.1.1 (Brevis) | KoalaBear^5 (~155 bits) | SWIRL + WHIR (k=4) | riscv 1 | riscv [261,119,110,109] | k_whir 4 | WHIR query 20; folding 5; mu 15; LogUp 18 | Poseidon2 KoalaBear (32-byte digest) | **"128 bits of provable, round-by-round (RBR) soundness"**. riscv/recursion use UDR, compress/embed use list decoding m=2 | soundcalc: 128 (mixed) | riscv max stacked height 23 | YES: KoalaBear^4 → ^5 and 100 → 128 bits (v3.1.1, soundcalc PR #97, 2026-11) |
| Ziren (ZKM) | KoalaBear^? (extension degree UNVERIFIED; test config uses ^3) | Jagged + WHIR | start log_inv_rate 1 (env override) | solved per round (e.g. 256 @ rho=1/2 UDR) | WHIR fold 4 | query 22; batch 14 | Poseidon2 KoalaBear / BN254 wrap | 128 per component (env `ZIREN_SOUNDNESS_TARGET_BITS`). Round 0 UDR, later rounds Johnson m=3 | none external | – | Likely new (WHIR rewrite); dates UNVERIFIED |
| Binius64 (FRI-Binius / Basefold) | GF(2^128) (B128) | binary FRI | config-dependent | `ceil(96 / -log2((1+rho)/2))` | – | – | SHA-256 | SECURITY_BITS = 96, query phase in UDR (DP24 Sec 5.2), i.e. provable | query phase only | – | UNVERIFIED |
| Venus 0.1.6 (soundcalc only) | Goldilocks^3 | FRI | e.g. Dma 1 | e.g. 229 | [8,8,8,8,8,4] | query 16 | – | 128 JBR (soundcalc) | 128 JBR | 2^21 | added to soundcalc 2026-05 |
| zkDTVM 0.8.0 (soundcalc only) | KoalaBear^5 | Jagged+FRI, SWIRL+WHIR | core 1 | core 261 | arity 2 | batching 10 / query 20 | Poseidon2 (248) | 128 (UDR for core) | soundcalc 128 (mixed) | 2^22 | added 2026-05/07 |
| Ceno (Scroll) | Goldilocks-based (UNVERIFIED) | recursion via OpenVM-v2-style WHIR | – | – | – | – | – | Only a test config found (security_bits 5). Production params UNVERIFIED | – | – | – |

## Per-system notes with permalinks

### EF soundcalc (key cross-system source)
- Repo: https://github.com/ethereum/soundcalc (HEAD `aa654545cf8ce168d08a585a0e05876580e8bb21`, 2026-11-16). There is also a Lean port: https://github.com/symbolicsoft/soundcalc-lean (pushed 2026-12-03, not inspected).
- Covers: Airbender, Miden, OpenVM (1.5), OpenVM2, Pico, RISC0, SP1, Venus, ZisK, zkDTVM, plus DummySTIR/DummyWHIR. Supported PCSs: FRI, STIR, WHIR. Supported proof systems: DEEP-ALI, Jagged PCS, SWIRL. Regimes: **UDR and JBR only**. CBR (the conjectured capacity regime) was removed after DG25 and CS25 ([README "Incorporation of recent work"](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/README.md); removal commit https://github.com/asn-d6/soundcalc/commit/ffaeb81dbb450b7c905c90338af8304c2bbfeb60; BCHKS25 UDR commit 89d4f0f, JBR commit 0f91fba).
- Formulas:
  - UDR: proximity parameter (1−ρ)/2; linear error `(γ n + 1)/|F|` ([unique_decoding.py#L11-L27](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/proxgaps/unique_decoding.py#L11-L27)).
  - JBR: BCHKS25 Thm 4.2 with m = max(⌈√ρ/(2η)⌉, 3). The code notes a factor-2 typo in the paper, confirmed by its authors. Error `((2(m+½)^5 + 3(m+½)γρ) n / (3ρ√ρ) + (m+½)/√ρ)/|F|`. Default gap η = √ρ/100 if |F| > 2^150, else max(ρ/20, √ρ/100) ([johnson_bound.py#L7-L143](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/proxgaps/johnson_bound.py#L7-L143)).
  - FRI query phase: `(1−pp)^q · 2^-grinding` ([fri.py#L227-L241](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/pcs/fri.py#L227-L241)). Commit rounds: [fri.py#L211-L225](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/pcs/fri.py#L211-L225).
- Security is computed as round-by-round IOP soundness. It does not yet cover the BCS compilation or QROM.
- Summary table ([reports/summary.md](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/reports/summary.md)) lists only VMs with ≥100 bits and <600 KiB:

| zkVM | Version | Bits (regime) | Proof (exp/worst) | System | Field |
|---|---|---|---|---|---|
| OpenVM2 | 2.0.0 | 100 (mixed) | 270/270 KiB | SWIRL+WHIR | BabyBear^4 |
| Pico | 3.1.1 | 128 (mixed) | 292/292 | SWIRL+WHIR | KoalaBear^5 |
| SP1 | 6.1.0 | 100 (UDR) | 524/555 | Jagged+FRI | KoalaBear^4 |
| Venus | 0.1.6 | 128 (JBR) | 268/274 | DEEP-ALI+FRI | Goldilocks^3 |
| ZisK | 1.4.0-alpha | 128 (JBR) | 240/247 | FRI + STIR | Goldilocks^3 |
| zkDTVM | 0.8.0 | 128 (mixed) | 200/200 | Jagged+FRI, SWIRL+WHIR | KoalaBear^5 |

- Not in the summary (below the bar), UDR / JBR total bits:
  - Airbender: 64 / 67 (proof ~1834 KiB)
  - Miden: 38 / 55 (stale `RECURSIVE_96_BITS` preset from Winterfell-era miden-vm `fde5256`)
  - RISC0: 33 / 48 (Sept 2024 params)
  - OpenVM 1.5: 100 UDR / 79 JBR (7.7 MB proof)
- Config files (soundcalc/zkvms/*/*.toml):
  - [airbender.toml#L27-L54](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/zkvms/airbender/airbender.toml#L27-L54)
  - [risc0.toml#L11-L31](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/zkvms/risc0/risc0.toml#L11-L31)
  - [miden.toml#L1-L40](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/zkvms/miden/miden.toml)
  - [sp1.toml#L6-L28](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/zkvms/sp1/sp1.toml#L6-L28)
  - [zisk.toml#L4-L23](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/zkvms/zisk/zisk.toml#L4-L23) (STIR Final_Compressed near L3886)
  - [openvm2.toml#L4-L22](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/zkvms/openvm2/openvm2.toml#L4-L22)
  - [pico.toml#L40-L61](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/zkvms/pico/pico.toml#L40-L61)
  - [zkdtvm_v080.toml#L14-L36](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/zkvms/zkdtvm_v080/zkdtvm_v080.toml#L14-L36)
  - [venus.toml](https://github.com/ethereum/soundcalc/blob/aa654545cf8ce168d08a585a0e05876580e8bb21/soundcalc/zkvms/venus/venus.toml)
- EF milestones (blog https://blog.ethereum.org/2025/12/18/zkevm-security-foundations):
  - M1, soundcalc integration: end of Feb 2026.
  - M2 "Glamsterdam": 100-bit provable (as estimated by soundcalc), final proof ≤600 KiB, recursion-architecture sketch. End of May 2026.
  - M3 "H-star": 128-bit provable, ≤300 KiB, formal recursion soundness argument. End of 2026.
- The README's background link: "Nico's summary" https://blog.zksecurity.xyz/posts/proximity-conjecture/

### StarkWare Stone / SHARP
- Stone e2e example params: n_queries 18, log_n_cosets 4, PoW 24, fri_step_list [0,4,3], last_layer_degree_bound 64, field PrimeField0 (Stark252), no extension. That is 18·4+24 = 96 Toy bits ([e2e_test/CairoZero/cpu_air_params.json#L1-L17](https://github.com/starkware-libs/stone-prover/blob/1414a545e4fb38a85391289abe91dd4467d268e1/e2e_test/CairoZero/cpu_air_params.json#L1-L17)). Stone repo last pushed 2024-09.
- L1 Solidity verifier rule: `require(nQueries * logBlowupFactor + proofOfWorkBits >= numSecurityBits)` and `proofOfWorkBits >= minProofOfWorkBits` ([StarkVerifier.sol#L105-L153](https://github.com/starkware-libs/starkex-contracts/blob/f3b250690c5d927a6e398e9c1735d9193a643034/evm-verifier/solidity/contracts/StarkVerifier.sol#L105-L153)).
- Deployed constructor args, from L2BEAT discovery ([shared-sharp-verifier/discovered.json @ d8c0e01](https://github.com/l2beat/l2beat/blob/d8c0e01c7d0bceb14460e94667af1195a1a4d4bc/packages/config/src/projects/shared-sharp-verifier/discovered.json)):
  - `CpuVerifier*_2026_13` (Starknet 0x71574057…, Recursive, Dex, Perpetual, Small, AllSolidity, RecursiveLargeOutput) and `Level2CpuFrilessVerifier`: numSecurityBits=96, minProofOfWorkBits=30.
  - Older `CpuFrilessVerifier` instances: 80 / 0.
- Since Starknet 0.14.0, SHARP uses Stwo for everything except recursive tree roots, which are still proven with Stone (docs.starknet.io). The production SHARP Stone query count and blowup were not found: UNVERIFIED.
- L2BEAT's Stwo page says "Stwo targets 96 bits of cryptographic security + 30 bits of PoW grinding". The contract it cites (0x3d57…) is actually an 80/0 CpuFrilessVerifier, so treat that claim with caution.

### Stwo
- Production default: [stwo-cairo crates/prover/src/prover.rs#L405-L433](https://github.com/starkware-libs/stwo-cairo/blob/2b1fb4ded5496fb2db4e8261cd5ee5ef6b710839/crates/prover/src/prover.rs#L405-L433). The comment reads "The default prover parameters for prod use (96 bits of security). The formula is `security_bits = pow_bits + log_blowup_factor * n_queries`" with pow 26, log_blowup 1, n_queries 70, last-layer log deg 0, fold_step 1.
- README: "Default parameters target **96 bits of conjectured soundness** against the FRI list-decoding regime" ([README.md#L146](https://github.com/starkware-libs/stwo-cairo/blob/2b1fb4ded5496fb2db4e8261cd5ee5ef6b710839/README.md#L146), [#L250](https://github.com/starkware-libs/stwo-cairo/blob/2b1fb4ded5496fb2db4e8261cd5ee5ef6b710839/README.md#L250)).
- Cairo verifier floor: `const SECURITY_BITS: u32 = 96` ([cairo_air/src/lib.cairo#L90](https://github.com/starkware-libs/stwo-cairo/blob/2b1fb4ded5496fb2db4e8261cd5ee5ef6b710839/stwo_cairo_verifier/crates/cairo_air/src/lib.cairo#L90)), enforced through `min_security_bits` (verifier_core/src/verifier.cairo#L52-L67).
- Multiverifier circuit: pow 27, blowup log 3, 23 queries, fold_step 4, i.e. "27 + 3 * 23 = 96" ([multiverifier_consts.cairo#L7-L22](https://github.com/starkware-libs/stwo-cairo/blob/2b1fb4ded5496fb2db4e8261cd5ee5ef6b710839/stwo_cairo_verifier/crates/circuit_air/src/multiverifier_consts.cairo#L7-L22)).
- `INTERACTION_POW_BITS = 24` ([crates/cairo-air/src/verifier.rs#L244-L248](https://github.com/starkware-libs/stwo-cairo/blob/2b1fb4ded5496fb2db4e8261cd5ee5ef6b710839/crates/cairo-air/src/verifier.rs#L244-L248)); the multiverifier circuit uses 20.
- Library: `security_bits() = pow_bits + log_blowup*n_queries` ([stwo core/pcs/mod.rs#L45-L68](https://github.com/starkware-libs/stwo/blob/d5a6afa9be3bea86032156401d37c079ddd3204d/crates/stwo/src/core/pcs/mod.rs#L45-L68); [core/fri.rs#L31-L73](https://github.com/starkware-libs/stwo/blob/d5a6afa9be3bea86032156401d37c079ddd3204d/crates/stwo/src/core/fri.rs#L31-L73)). Default PcsConfig is pow 10, FriConfig(0,1,3,1), which is 13 bits (test only).
- Post-Nov-2025 commits found only for fold_step (2026-04), lifting size (2026-05/07) and the README rewrite (2026-05-13). No move to provable parameters was found. Max trace log size: UNVERIFIED.

### Plonky2 / Starky / Lighter
- [plonky2 circuit_data.rs#L101-L119](https://github.com/0xPolygonZero/plonky2/blob/5d9da5a65bbcba2c66eb29c035090eb2e9ccb05f/plonky2/src/plonk/circuit_data.rs#L101-L119): rate_bits 3, 28 queries, PoW 16, ConstantArityBits(4,5), security_bits 100, cap_height 4. Repo archived (last push 2025-07-01).
- [starky config.rs#L50-L64](https://github.com/0xPolygonZero/plonky2/blob/5d9da5a65bbcba2c66eb29c035090eb2e9ccb05f/starky/src/config.rs#L50-L64): "Targets ~100 bit conjectured security", rate_bits 1, 84 queries, PoW 16.
- Lighter: [circuit/src/types/config.rs#L69-L84](https://github.com/elliottech/lighter-prover/blob/f323a76b95004f6aa41b2a28af525036393c3537/circuit/src/types/config.rs#L69-L84) uses the same 3/28/16 values. Its p3 ECDSA STARK uses rate_bits 2, 42 queries, 16 PoW ([p3/crates/p3-ecdsa/src/prove.rs#L79-L92](https://github.com/elliottech/lighter-prover/blob/f323a76b95004f6aa41b2a28af525036393c3537/p3/crates/p3-ecdsa/src/prove.rs#L79-L92)).

### Plonky3
- [fri/src/config.rs#L102-L104](https://github.com/Plonky3/Plonky3/blob/0d803737b681774186cd283b1fd2d8e493655c82/fri/src/config.rs#L102-L104): `conjectured_soundness_bits = log_blowup*num_queries + query_proof_of_work_bits`.
- Presets ([config.rs#L155-L231](https://github.com/Plonky3/Plonky3/blob/0d803737b681774186cd283b1fd2d8e493655c82/fri/src/config.rs#L155-L231)):
  - new_benchmark: blowup log 1, 100 queries, query PoW 16.
  - high_arity: max_log_arity 3, batch PoW 10.
  - zk: blowup log 2.
- New `security/` crate:
  - [proximity.rs](https://github.com/Plonky3/Plonky3/blob/0d803737b681774186cd283b1fd2d8e493655c82/security/src/proximity.rs) implements UDR and LDR (BCHKS25 explicit m, DKT26 ePrint 2026/2056 Thm 5.12).
  - [CHANGELOG](https://github.com/Plonky3/Plonky3/blob/0d803737b681774186cd283b1fd2d8e493655c82/security/CHANGELOG.md): v0.8.0 (2026-09-23) "integrate legacy conjectured regime", "enforce PCS budgets", WHIR over binary domains.
- zkVMs on Plonky3: SP1 (via slop), OpenVM, Pico, Ziren, zkDTVM, Lighter (p3 fork), Miden (p3-derived lifted STARK).

### RISC Zero
- [risc0/zkp/src/lib.rs#L35-L54](https://github.com/risc0/risc0/blob/6b4b78dca096e7689b38faebec56f19c48afdf29/risc0/zkp/src/lib.rs#L35-L54): MIN_CYCLES_PO2 13, MAX_CYCLES_PO2 24, QUERIES 50, INV_RATE 4, FRI_FOLD 16, FRI_MIN_DEGREE 256. No FRI grinding.
- [soundness.rs#L15-L35](https://github.com/risc0/risc0/blob/6b4b78dca096e7689b38faebec56f19c48afdf29/risc0/zkp/src/prove/soundness.rs#L15-L35) lists four regimes: Toy, BCIKS conj. 8.4, proven LDR, proven UDR. It states "on-chain verifier contracts target 97 bits of conjectured soundness, using the Toy Problem Conjecture … SEGMENT_SIZE 2^20 … 2^24 reduces the result to 95 bits".
- [security-model.md#L61-L69](https://github.com/risc0/risc0/blob/6b4b78dca096e7689b38faebec56f19c48afdf29/website/api/security-model.md#L61-L69): RISC-V prover 96 bits and recursion 99, under "Random Oracle Model + Toy Problem Conjecture".
- Last parameter commit: 5808e65 (2024-09-03, "updating to 97 bits"). No post-Nov-2025 soundness changes.

### SP1 (Succinct)
- [crates/primitives/src/fri_params.rs#L1-L59](https://github.com/succinctlabs/sp1/blob/2ff177d60023b0019385772eaef968957bd39ef7/crates/primitives/src/fri_params.rs#L1-L59):
  - CORE/RECURSION_LOG_BLOWUP 2, SHRINK/WRAP 3.
  - SP1_TARGET_BITS_OF_SECURITY 100, SP1_PROOF_OF_WORK_BITS 16, SP1_SHRINK_WRAP_POW_BITS 22.
  - `unique_decoding_queries = ceil((100 − pow)/−log2(0.5+ρ/2))`, giving 124 for core and 94 for shrink/wrap.
- The PCS is the Jagged PCS over Basefold (multilinear FRI) on KoalaBear^4, not univariate FRI.
- Legacy comment in [slop/crates/primitives/src/lib.rs#L25-L31](https://github.com/succinctlabs/sp1/blob/2ff177d60023b0019385772eaef968957bd39ef7/slop/crates/primitives/src/lib.rs#L25-L31): `default_fri_config()` = (1, 94, 16), "relies on a conjecture … Given Gruen and Diamond's recent result, we have increased the number of queries to 94".
- slop also contains a WHIR config (90/15 queries), usage UNVERIFIED.
- History: 67412f6 (2025-11-05) "100 bits of provable security for core, compress"; c124824 (2025-12-01); bc46aae (2025-12-02) "provable shrink + wrap"; b69a2db (2026-04-28) soundcalc script. Generator: crates/prover/scripts/gen_soundcalc_toml.rs.

### Miden VM
- [crates/air/generated/src/vm/config.rs#L12-L43](https://github.com/0xMiden/miden-vm/blob/4c47df226d69f220163205ffdb802a5be03dbba6/crates/air/generated/src/vm/config.rs#L12-L43): LOG_BLOWUP 3, arity 4, final degree 128, folding PoW 4, DEEP PoW 12, NUM_QUERIES 27, QUERY_POW_BITS 17. The comment says "gives the query round exactly 96 conjectured bits".
- Precompile VM uses the same values: [precompiles/policy.rs#L12-L22](https://github.com/0xMiden/miden-vm/blob/4c47df226d69f220163205ffdb802a5be03dbba6/crates/air/generated/src/precompiles/policy.rs#L12-L22).
- Proven: [crates/lib/core/tests/stark/security_proven.rs#L50-L56](https://github.com/0xMiden/miden-vm/blob/4c47df226d69f220163205ffdb802a5be03dbba6/crates/lib/core/tests/stark/security_proven.rs#L50-L56), "The deployed preset is list-decoding limited … 57-bit bound" (height 2^20).
- The on-chain/MASM estimators `compute_conjectured_security_level` and `compute_proven_security_level` (UDR/LDR) are in crates/lib/core/asm/stark/security.masm.
- Hash: Eidos. Field: Goldilocks^2 ("125-bit challenge support").

### Winterfell
- [air/src/proof/security.rs#L26-L48](https://github.com/facebook/winterfell/blob/2f78ee9bf667a561bdfcdfa68668d0f9b18b8315/air/src/proof/security.rs#L26-L48): conjectured = min(field_bits·ext − 1, log2(blowup)·q + grinding [if ≥80], collision). This follows ePrint 2021/582 Eq. (19).
- Proven UDR/LDR at L73-L305 (Ha22-based; MAX_PROXIMITY_PARAMETER 1000).
- Bounds: q ≤ 255, blowup 2..128, grinding ≤ 32, folding 2..16, remainder ≤ 255 (options.rs#L18-L27).
- No release after v0.13.1 (2025-07-19).

### zkSync Airbender
- [verifier_common/src/pow_config_worst_constants.rs#L1-L50](https://github.com/matter-labs/zksync-airbender/blob/0decdcdb515e3db01178bf20aac20c18ea6168e2/verifier_common/src/pow_config_worst_constants.rs#L1-L50):
  - MAX_TRACE_LEN_LOG2 24, MAX_CHALLENGE_FIELD_SIZE_LOG2 124, max folding log2 4.
  - 100-bit config: query PoW 28, 87 queries, folding PoW 5, DEEP alpha PoW 12, quotient-z PoW 6, lookup 5, memory 8.
  - 80-bit config: 63 queries.
- [verifier_common/src/security_100.rs#L1-L4](https://github.com/matter-labs/zksync-airbender/blob/0decdcdb515e3db01178bf20aac20c18ea6168e2/verifier_common/src/security_100.rs#L1-L4).
- Query formula is Toy plus 20%: [tools/pow_config_generator/src/pow_computation.rs#L23-L33](https://github.com/matter-labs/zksync-airbender/blob/0decdcdb515e3db01178bf20aac20c18ea6168e2/tools/pow_config_generator/src/pow_computation.rs#L23-L33).
- L2BEAT: the initial release targeted 81 bits. soundcalc gives proven UDR 64 / JBR 67.

### zkSync Era Boojum
- [zksync-protocol circuit_definitions/src/lib.rs#L12-L52](https://github.com/matter-labs/zksync-protocol/blob/2a2ecb3bfcccc46758826d3b0d11933b95e511be/protocol/crates/circuit_definitions/src/lib.rs#L12-L52): lde 2, cap 16, SECURITY_BITS_TARGET 100, pow_bits 0, L1_SECURITY_BITS 80, EXTRA_FRI_QUERIES false. v34 is dated 2026-11-10.
- The exact query count derivation inside boojum (num_queries = security_level/log2(lde)) is UNVERIFIED.

### OpenVM
- [stark-backend crates/stark-sdk/src/config/mod.rs#L24-L44](https://github.com/openvm-org/stark-backend/blob/a6b4761ad9a098f3a166740d22ad60b96400cd65/crates/stark-sdk/src/config/mod.rs#L24-L44): "These configurations target 100-bits of proven round-by-round (RBR) security with BabyBear … BabyBear^4". Values: K_WHIR 4, query PoW 20, max final poly log 10, log blowup app 1 / leaf 2 / internal 3 / root 4 / hook 2, MAX_APP_LOG_STACKED_HEIGHT 24.
- Proximity strategy per layer ([#L121-L193](https://github.com/openvm-org/stark-backend/blob/a6b4761ad9a098f3a166740d22ad60b96400cd65/crates/stark-sdk/src/config/mod.rs#L121-L193)): app and leaf UniqueDecoding, internal ListDecoding{m:2}.
- In-repo calculator: crates/stark-backend/src/soundness/calculator.rs.

### ZisK
- Parameters are produced by the pil2 setup from the proving key, then exported to soundcalc by `proofman-cli soundness`.
- [pil2-proofman-js src/setup/security.js#L4](https://github.com/0xPolygonHermez/pil2-proofman-js/blob/ccc489f51e4f3f881dd99e6ffa251700df13f3d2/src/setup/security.js#L4): `DEFAULT_TARGET_SECURITY_BITS = 128`, with UDR and JBR classes. Commits 2025-12-12..17: "Dynamic security setting", "Fix proximity gap calculator", "Fix DEEP error".
- Per-AIR grinding overrides: [zisk setup/starkstructs.poseidon.json](https://github.com/0xPolygonHermez/zisk/blob/177ba88fd2d3ee96f52b21cef0047080515dc30b/setup/starkstructs.poseidon.json).

### Pico (Brevis)
- [docs/soundness/README.md#L3-L131](https://github.com/brevis-network/pico/blob/fcfa504624657d0c417c43f1233d5d891f293ff9/docs/soundness/README.md):
  - "targets 128 bits of provable, round-by-round (RBR) soundness"; KoalaBear^5 (~154.94 bits); k_whir 4.
  - riscv and recursion use unique decoding; compress and embed use list decoding m=2.
  - Grinding: 20 per WHIR query round, 18 for LogUp.
  - riscv log_blowup 1, max stacked height 23.
- Manifest: mle-core/tests/soundness_manifest.json, checked in CI.

### Ziren (ZKM)
- [crates/pcs/src/whir/jagged.rs#L100-L228](https://github.com/ProjectZKM/Ziren/blob/36b5efeb7315fd4d78be2730930cdf4656581925/crates/pcs/src/whir/jagged.rs#L100-L228):
  - Round 0 UDR: "rho = 2^-1 : 256 · 0.415037 + 22 = 128.25 (unique decoding)".
  - Later rounds Johnson m=3: "rho = 2^-4 : 60 · 1.777608 + 22 = 128.66".
  - Target 128 per component (env-overridable), query grind 22, batch grind 14, start log_inv_rate 1.
- default_whir_config (90/15 queries, PoW 10) is in crates/pcs/src/whir/config.rs#L73-L105 (likely a default or test value).

### Binius64
- [crates/verifier/src/verify.rs#L37](https://github.com/binius-zk/binius64/blob/487127b4af96f5d0c0bf2c960fcd0c706ef13b11/crates/verifier/src/verify.rs#L37): `SECURITY_BITS = 96`.
- [crates/iop/src/fri/common.rs#L447-L460](https://github.com/binius-zk/binius64/blob/487127b4af96f5d0c0bf2c960fcd0c706ef13b11/crates/iop/src/fri/common.rs#L447-L460): queries = ceil(96 / −log2((1+ρ)/2)), "sets the proximity parameter … to the unique decoding radius" (DP24). This counts the query phase only.
- The older IrreducibleOSS/binius repo is archived (2025-09).

### Not covered / unverified
- Jolt: not FRI-based (Dory/HyperKZG), skipped.
- Linea: not FRI (lattice/Vortex + PLONK), skipped.
- Ceno: production params not found.
- Venus and zkDTVM: only soundcalc configs inspected; upstream repos not located.
- Starknet SHARP production Stone `n_queries`/blowup: UNVERIFIED.
- Max trace sizes for Stwo: UNVERIFIED.
