# Baseline audit of the 11 "shorter than every public chain" claims

Date: 2026-12-10. Read-only audit. RECORDS.md, RESULT.md and paper/main.tex were not edited.
Cost = S + M (squarings + multiplications). "Ours" is from RESULT.md table A.

## Summary

The sources show that **10 of the 11 claims are already beaten by public chains**. Most of these were
published on Neill Clift's page https://additionchains.com/LargeChains.html, which RECORDS.md does not cite:

- Brian Smith's collection, supplied 1 Nov 2026. The chain files are Last-Modified 2 Nov 2026.
- VerifyHash's chains, on GitHub and Zenodo on 10 Dec 2026 between 04:35 and 12:24 UTC. Our commit 0b2c3012 is 19:24 UTC the same day. VerifyHash's DOIs, such as 10.5281/zenodo.25039706, are lower numbers than ours (zenodo.25068392).

Against code that ships in libraries today:

- P-256 and P-384 are only **TIES** with ring.
- Ed448 q-2 is the only claim not beaten by any public chain found.

Every shorter public chain listed below was downloaded and replayed here with exact integers by
`/tmp/audit_scripts/seqcheck.py`. The checks were: each element is the sum of two earlier elements, the last element is the stated exponent, and the S/M counts.

| # | exponent | best deployed today (library @ commit: S+M) | best public chain (any source) | ours | vs deployed | overall verdict |
|---|---|---|---|---|---|---|
| 1 | P-256 n-2 | **ring** @ b287c58: **289 = 254S+35M**. BoringSSL, AWS-LC, OpenSSL, Go and libtorsion ship 292 = 254S+38M | **281**: Smith 252S+29M (file dated 2 Nov 2026); VerifyHash 253S+28M | 289 = 253S+36M | TIE | **BEATEN** (-8) |
| 2 | P-384 n-2 | **ring** @ b287c58: **430 = 382S+48M**. libtorsion 433. BoringSSL, AWS-LC, OpenSSL and Go use generic windowed exponentiation; RustCrypto uses safegcd | **418** = 379S+39M (VerifyHash); 419 = 377S+42M (Smith, 2 Nov); 421 = 380S+41M (TTaoGaming, 29 Sep 2026) | 430 = 381S+49M | TIE | **BEATEN** (-12) |
| 3 | Curve25519 l-2 | **Zig std** @ 18ce961f: **283 = 249S+34M**. curve25519-dalek @ 0040d7b0 and libtorsion ship 284 = 250S+34M | **275**: Smith 243S+32M (2 Nov); VerifyHash 249S+26M. TTaoGaming claims 279 (not replayed) | 281 = 248S+33M | new (-2) | **BEATEN** (-6) |
| 4 | Ed448 q-2 | **libtorsion** @ 64eb3cb7: **507 = 443S+64M**. libdecaf @ 41f5d283 is 551 = 443S+108M (sliding window, simulated). RustCrypto ed448-goldilocks @ 42d76c29 uses binary exponentiation, 773 = 445S+328M. circl, OpenSSL and BoringSSL have no scalar inversion | addchain 504 | 498 = 445S+53M | new (-9) | **STILL NEW** (-6 vs public) |
| 5 | BLS12-381 Fp (p+1)/4 | **gnark-crypto** @ b9ff0436: **449 = 373S+76M**. zkcrypto/bls12_381 @ 24f6b89c: 452 = 381S+71M | **437** = 375S+62M (VerifyHash) | 446 = 373S+73M | new (-3) | **BEATEN** (-9) |
| 6 | BLS12-381 Fp (p-3)/4 | **gnark** 449 = 374S+75M and **Constantine** @ fef3be67 449 = 374S+75M. zkcrypto 453 = 381S+72M; blst @ 4135abfb 457 = 377S+80M | **437** = 375S+62M (VerifyHash) | 446 = 375S+71M | new (-3) | **BEATEN** (-9) |
| 7 | BLS12-381 Fp p-2 | **zkcrypto/bls12_381** @ 24f6b89c: **455 = 382S+73M**. blst FLT path 460 = 379S+81M (its default is safegcd); gnark and Constantine use GCD. addchain 450 | **440** = 378S+62M (VerifyHash) | 448 = 380S+68M | new (-7) | **BEATEN** (-8) |
| 8 | BN254 Fp (p+1)/4 | **gnark** @ b9ff0436: **300 = 246S+54M** | **291** = 250S+41M (VerifyHash) | 297 = 249S+48M | new (-3) | **BEATEN** (-6) |
| 9 | BN254 Fp (p-3)/4 | **gnark** 301 = 245S+56M and **Constantine** 301 = 245S+56M | **291** = 250S+41M (VerifyHash) | 297 = 250S+47M | new (-4) | **BEATEN** (-6) |
| 10 | BLS12-381 Fr TS (t-1)/2 | **zkcrypto/bls12_381** @ 24f6b89c: **263 = 221S+42M** (added 2026-11-11). gnark 264 = 217S+47M | **255** = 220S+35M (VerifyHash) | 262 = 219S+43M | new (-1, not -2) | **BEATEN** (-7) |
| 11 | BN254 Fr TS (t-1)/2 | **gnark** @ b9ff0436: **270 = 221S+49M** | **260** = 221S+39M (VerifyHash) | 266 = 222S+44M | new (-4) | **BEATEN** (-6) |

Other corrections to the current write-up:

- "Every new chain uses fewer multiplications than the chain it replaces" is false in three cases:
  - ring P-256 uses 35M; ours uses 36M.
  - ring P-384 uses 48M; ours uses 49M.
  - zkcrypto BLS12-381 Fr (t-1)/2 uses 42M; ours uses 43M.
- The P-384 row of RESULT.md and the paper says "433 = 381S+52M (Brian Smith; ring)". ring has not shipped that chain since March 2026 (commits 4917a48366, 56ac0fb4b7).
  - ring's P-256 289 chain landed on 2024-10-14 (befdc87ac7, "Use 3 fewer squarings for P-256 scalar inversion"). It is in the released ring 0.17.14.
  - The paper's statement that ring uses Smith's chains is wrong for both curves.
- blst counts: I get 460 for p-2 and 457 for (p-3)/4. RECORDS.md says 461 and 458, so they are off by one. The verdict does not change.

## Evidence per row (file, and how it was counted)

Every count below was made by transcribing or parsing the shipped code into an exponent tracker. Each squaring doubles the exponent and adds 1 to S; each multiplication adds the two exponents and adds 1 to M. Copies, Montgomery conversions and to/from-Montgomery multiplications are not counted. Every final exponent was checked against the target computed from the curve constants. Scripts are in `/tmp/audit_scripts/`. Shallow clones are in `/tmp/audit_src.I5Do/`; ring is in `/tmp/ringpr.FsS6/ring`. Downloaded chains are in `/tmp/audit_web.Vabq/`.

### 1-2. P-256 / P-384 scalar inversion
- **ring** b287c58f (2026-11-07):
  - P-256 is `src/ec/suite_b/ops/p256.rs`, `p256_scalar_inv_to_mont`. I hand-transcribed it to `ring_p256.py`:
    - 6 single squarings and 12 multiplications build the table;
    - 8+1, 16+1, 64+1 and 32+1 build the ff/ffff/ffffffff/acc ladder;
    - 19 `sqr_mul_acc` steps add 128S+19M;
    - the value is n-2, total **254S+35M = 289**.
  - P-384 is `src/ec/suite_b/ops/p384.rs`, `p384_scalar_inv_to_mont`, transcribed to `ring_p384.py`. The value is n-2, total **382S+48M = 430**.
  - Both match the other agent's figures. This was an independent transcription; their script was not run.
- **BoringSSL** 1d2d3f51 (2026-12-10):
  - P-256 is `crypto/fipsmodule/ec/p256-nistz.cc.inc`, `ecp_nistz256_inv0_mod_ord` (Smith's chain, `kChain[27]`). Transcribed in `bssl_p256.py`: 254S+38M = 292.
  - P-384 and generic curves use `ec_simple_scalar_inv0_montgomery` → `bn_mod_inverse0_prime_mont_small` → `bn_mod_exp_mont_small`. This is generic windowed exponentiation, not a fixed chain.
- **AWS-LC** e92948bd: `crypto/fipsmodule/ec/p256-nistz.c` has the same table code and a byte-identical `{p,i}` list (md5 of the extracted list matches BoringSSL), so it is 292. P-384 is generic (scalar.c).
- **OpenSSL** 4def4d14: `crypto/ec/ecp_nistz256.c`, `ecp_nistz256_inv_mod_ord` has an identical precomputation and an identical 27-step list, so it is 292. P-384 has no ord-inverse method; the default is `ec_field_inverse_mod_ord` (BN_mod_exp_mont by order-2).
- **Go** aeff46ae: `src/crypto/internal/fips140/nistec/p256_ordinv.go`, `P256OrdInverse`. Transcribed in `go_p256.py`: 254S+38M = 292. P-384 uses `crypto/internal/fips140/ecdsa/ecdsa.go` `inverse()` → `bigmod.Nat.Exp(k, nMinus2)`, which is generic. There is no P-384 order chain.
- **RustCrypto** elliptic-curves 42d76c29:
  - p256 `Scalar::invert` = crypto-bigint `invert_odd_mod`, which is safegcd / Bernstein–Yang.
  - p384 `Scalar` uses `primefield::monty_field_arithmetic`, which is also a crypto-bigint safegcd inverse. Neither uses a chain.
- **libtorsion** (bcoin-org, `src/fields/scalar.h` @ 64eb3cb7): q256 is 292 and q384 is 433 (Smith's chains), parsed by `torsion_eval.py`.
- **Public chains:**
  - `additionchains.com/p256-scalar-inverse-example.txt` (Smith, Last-Modified 2026-11-02): 281 = 252S+29M.
  - `LargeChains/VerifyHash/p256-scalar-inverse-281.txt`: 281 = 253S+28M (github.com/verifyhash/p256-scalar-inv-281, 2026-12-10 10:53Z).
  - `p384-scalar-inverse-example.txt` (Smith, 2026-11-02): 419 = 377S+42M.
  - `LargeChains/VerifyHash/p384-scalar-inverse-418.txt`: 418 = 379S+39M (repo created 2026-12-10 11:44Z).
  - TTaoGaming/addition-chain-search `chains/p384/certificates/p384_421.txt` (committed 2026-09-29): 421 = 380S+41M, replayed.
  - Independent evidence that Smith's chains were public in November: elder-plinius/V3R1T4S `known-knowns/ecc-inversion-addition-chains/2026-11-12-.../the-record-we-beat/RECORD.md` (commit 2026-11-28). It records fetching LargeChains.html on 2026-11-10 and 2026-11-12.
  - mmcloughlin/addchain `doc/results.md` was last changed in 2024 and still lists 292 and 433 as best known.

### 3. Curve25519 l-2
- **curve25519-dalek** 0040d7b0: `curve25519-dalek/src/scalar.rs`, `UnpackedScalar::montgomery_invert`. Transcribed in `dalek.py`: 250S+34M = 284.
- **Zig std** (master 18ce961f): `lib/std/crypto/25519/scalar.zig`, `Scalar.invert`. Transcribed in `zig25519.py`: 249S+34M = **283**. This is the best deployed chain.
- libtorsion q25519 is 284.
- Monocypher `crypto_x25519_inverse` exponentiates by L-2 bit by bit (generic, not a fixed chain). This was read only briefly.
- **Public chains:**
  - `additionchains.com/curve25519-scalar-inverse-example.txt` (Smith, 2026-11-02): 275 = 243S+32M.
  - `LargeChains/VerifyHash/curve25519-scalar-inverse-275.txt` (verifyhash/curve25519-scalar-inv-275, 2026-12-10 04:35Z): 275 = 249S+26M.

### 4. Ed448 q-2
- **libtorsion** `src/fields/scalar.h` `q448_sc_invert`, parsed by `torsion_eval.py`: value q-2, **443S+64M = 507**.
- **libdecaf** (sourceforge ed448goldilocks @ 41f5d283), `src/per_curve/scalar.tmpl.c` `scalar_invert`: 3-bit sliding window. Simulated exactly by `decaf_sim.py`: 443S+108M = 551. This matches RESULT.md.
- **RustCrypto ed448-goldilocks** `src/field/scalar.rs` `invert` → `exp_vartime` is binary, 445S+328M = 773. dignifiedquire/cx448 and emberian/dregg-id are the same kind (binary).
- circl `ecc/goldilocks`: no scalar inverse.
- addchain 0.4.0: 504 (repo baseline/).
- additionchains.com has no Ed448 scalar row.
- GitHub code search for the q-2 hex (`2378c292ab5844f1`, `ab5844f1`) and for phrases about Ed448 scalar-inversion chains turned up nothing shorter.
- **The claim stands: 498 vs 504 public and 507 deployed.**

### 5-9. BLS12-381 and BN254 base field
- **gnark-crypto** b9ff0436: `ecc/{bls12-381,bn254}/fp/element_exp.go`, functions `ExpBySqrtPp1o4` and `ExpBySqrtPm3o4`, interpreted by `gnark_eval.py`:
  - BLS12-381: 373S+76M = 449 and 374S+75M = 449.
  - BN254: 246S+54M = 300 and 245S+56M = 301.
  - Exponents verified.
- **Constantine** fef3be67: `constantine/named/constants/{bls12_381,bn254_snarks}_sqrt.nim` `invsqrt_addchain`, interpreted by `nim_eval.py`:
  - BLS12-381: 374S+75M = 449.
  - BN254: 245S+56M = 301.
  - Inversion is GCD (`invmod`).
- **blst** 4135abfb, interpreted by `blst_eval.py` with comments stripped:
  - `src/recip-addchain.h`: 379S+81M = 460 (p-2).
  - `src/sqrt-addchain.h`: 377S+80M = 457 ((p-3)/4).
  - The default `reciprocal_fp` is `ct_inverse_mod_384` (safegcd); the FLT chain is used for Fp2 and in e1.c.
- **zkcrypto/bls12_381** 24f6b89c (chains added 2026-11-11, addchain 0.3.1): `src/chains/fp.rs` and `src/chains/p_minus3_over4.rs`, interpreted by `rs_let_eval.py`:
  - (p+1)/4: 381S+71M = 452.
  - p-2: 382S+73M = 455.
  - (p-3)/4: 381S+72M = 453.
- halo2curves a9bf4473: no fixed chains. Sqrt uses `pow_vartime`.
- arkworks and mcl were not cloned. I did not confirm in source that they lack fixed chains.
- **Public chains**, from verifyhash/bls12-381-addition-chains (created 2026-12-10 07:39Z, Zenodo 10.5281/zenodo.25039706) and verifyhash/bn254-addition-chains (2026-12-10 08:15Z, Zenodo 10.5281/zenodo.25039920), mirrored on additionchains.com `LargeChains/VerifyHash/`:
  - BLS12-381 p-2: 440 = 378S+62M.
  - BLS12-381 (p+1)/4 and (p-3)/4: 437 = 375S+62M each.
  - BN254 (p+1)/4 and (p-3)/4: 291 = 250S+41M each.

### 10-11. Tonelli–Shanks (t-1)/2 on the scalar fields
- gnark `ecc/{bls12-381,bn254}/fr/element_exp.go` `ExpBySqrtExp`: 217S+47M = 264 and 221S+49M = 270.
- **zkcrypto/bls12_381** `src/chains/scalar.rs` `pow_by_t_minus1_over2`: 221S+42M = **263**.
- **Public chains:**
  - VerifyHash `bls12_381_fr_sqrt_chain.txt`: 255 = 220S+35M.
  - VerifyHash `bn254_fr_sqrt_chain.txt`: 260 = 221S+39M.

## Not covered
- arkworks, mcl, wolfSSL sp_* order inverses, hacl-star Qinv, openHiTLS and firedancer were not counted. GitHub search hits for the P-256 n-2 hex in these turned up no chain claimed below 289. Code search covers default branches only.
- The TTaoGaming Curve25519 279 certificate (`chains/targets/curve25519/frontier/curve25519_scalar_279.json`) was not replayed.
- SHA-256 hashes of the downloaded chain files are listed by `shasum -a 256 /tmp/audit_web.Vabq/dl/*.txt`.
