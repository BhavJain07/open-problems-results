# Addition-chain costs: prior vs. found (cost = squarings + multiplications)

> **CORRECTION (2026-12-10).** See `BASELINE_AUDIT.md`, which is authoritative. 10 of the 11 "shorter than every public chain" claims below are wrong. Shorter public chains already existed for all ten:
> - Brian Smith's chains on Neill Clift's page https://additionchains.com/LargeChains.html, supplied 1 Nov 2026: P-256 281, P-384 419, Curve25519 275.
> - VerifyHash's chains on GitHub and Zenodo, 10 Dec 2026, before our upload: P-256 281, P-384 418, Curve25519 275, BLS12-381 Fp 437/437/440, BN254 Fp 291/291, BLS12-381 Fr TS 255, BN254 Fr TS 260.
>
> P-256 (289) and P-384 (430) only **tie** ring's deployed chains. ring does not use Smith's 292/433.
>
> **Only Ed448 q-2 = 498 (445S+53M) still stands.** It was re-checked on 2026-12-10 against Clift's page, VerifyHash's repos and Zenodo records, addchain's results and issues, and a GitHub code search. Deployed best is libtorsion 507 (443S+64M); addchain gives 504; libdecaf 551 (443S+108M).
>
> Other corrections:
> - blst counts are 460 (p-2) and 457 ((p-3)/4), not 461/458.
> - The claim "fewer multiplications" is false for ring P-256, ring P-384 and zkcrypto BLS12-381 Fr TS.
> - Zig std ships a 283 Curve25519 scalar chain.
> - Most "category B" improvements over addchain are also beaten by public chains: P-521 n-2 (Smith 563), Pallas/Vesta p-2 (VerifyHash 276/275), and the BLS12-381/BN254 scalar-field inversions.
>
> The paper was rewritten as version 2: "Addition chains for scalar inversion in deployed elliptic-curve libraries: an audit, and a shorter chain for Ed448" (`paper/main.tex`). The text below is the original, uncorrected record.


Prior sources: `addchain search` v0.4.0 run locally (baseline/), Brian Smith's hand-optimised chains
(re-evaluated from his page; used verbatim by curve25519-dalek, BoringSSL, Go crypto/internal/nistec, ring),
gnark-crypto `element_exp.go` (addchain-generated, deployed), blst `*-addchain.h`, Constantine `*_sqrt.nim`
(re-evaluated by src/records_tools/nim_chain_eval.py). Libraries checked that use no fixed chain for these
exponents: RustCrypto ed448-goldilocks (plain square-and-multiply), RustCrypto p256 / k256 and Plonky3
(GCD-based inversion), Constantine inversion (GCD).
The addchain results page (ext/addchain_results.md) lists as best known: 25519 field 265, P-256 field 266,
P-384 field 396, secp256k1 field 269 (all for p-3, the 'inverse squared' variant, not tabulated below), and
scalar inversion 25519 284 (addchain itself 283), P-256 292, P-384 433, secp256k1 290.

Every 'found' chain re-evaluated by an independent acc evaluator and by `addchain eval`.

| target | exponent | prior (source cost) | best prior | found | delta |
|---|---|---|---|---|---|
| curve25519_p/inv | p-2 | addchain 0.4.0 search 266, briansmith 265 | 265 | 266 (254S+12M) | +1 |
| curve25519_p/sqrt58 | (p-5)/8 | addchain 0.4.0 search 262 | 262 | 263 (251S+12M) | +1 |
| curve25519_p/sqrt38 | (p+3)/8 | addchain 0.4.0 search 262 | 262 | 262 (251S+11M) | +0 |
| curve25519_p/legendre | (p-1)/2 | addchain 0.4.0 search 264 | 264 | 264 (253S+11M) | +0 |
| curve25519_l/inv | p-2 | addchain 0.4.0 search 283, briansmith 284 | 283 | 281 (248S+33M) | **-2** |
| curve25519_l/sqrt58 | (p-5)/8 | addchain 0.4.0 search 278 | 278 | 278 (246S+32M) | +0 |
| curve25519_l/sqrt38 | (p+3)/8 | addchain 0.4.0 search 279 | 279 | 277 (245S+32M) | **-2** |
| curve25519_l/legendre | (p-1)/2 | addchain 0.4.0 search 281 | 281 | 281 (248S+33M) | +0 |
| ed448_p/inv | p-2 | addchain 0.4.0 search 460 | 460 | 461 (447S+14M) | +1 |
| ed448_p/sqrt | (p+1)/4 | addchain 0.4.0 search 454 | 454 | 454 (445S+9M) | +0 |
| ed448_p/isqrt | (p-3)/4 | addchain 0.4.0 search 457 | 457 | 458 (445S+13M) | +1 |
| ed448_p/legendre | (p-1)/2 | addchain 0.4.0 search 458 | 458 | 459 (446S+13M) | +1 |
| ed448_q/inv | p-2 | addchain 0.4.0 search 504 | 504 | 498 (445S+53M) | **-6** |
| ed448_q/sqrt | (p+1)/4 | addchain 0.4.0 search 502 | 502 | 497 (440S+57M) | **-5** |
| ed448_q/isqrt | (p-3)/4 | addchain 0.4.0 search 501 | 501 | 497 (441S+56M) | **-4** |
| ed448_q/legendre | (p-1)/2 | addchain 0.4.0 search 503 | 503 | 499 (444S+55M) | **-4** |
| p256_p/inv | p-2 | addchain 0.4.0 search 267 | 267 | 267 (255S+12M) | +0 |
| p256_p/sqrt | (p+1)/4 | addchain 0.4.0 search 260 | 260 | 260 (253S+7M) | +0 |
| p256_p/isqrt | (p-3)/4 | addchain 0.4.0 search 264 | 264 | 264 (253S+11M) | +0 |
| p256_p/legendre | (p-1)/2 | addchain 0.4.0 search 266 | 266 | 266 (254S+12M) | +0 |
| p256_n/inv | p-2 | addchain 0.4.0 search 294, briansmith 292 | 292 | 289 (253S+36M) | **-3** |
| p256_n/legendre | (p-1)/2 | addchain 0.4.0 search 293 | 293 | 290 (253S+37M) | **-3** |
| p256_n/ts | (t-1)/2 | addchain 0.4.0 search 289 | 289 | 284 (248S+36M) | **-5** |
| p256_n/t | t | addchain 0.4.0 search 290 | 290 | 285 (250S+35M) | **-5** |
| p384_p/inv | p-2 | addchain 0.4.0 search 398 | 398 | 398 (383S+15M) | +0 |
| p384_p/sqrt | (p+1)/4 | addchain 0.4.0 search 395 | 395 | 394 (381S+13M) | **-1** |
| p384_p/isqrt | (p-3)/4 | addchain 0.4.0 search 395 | 395 | 394 (381S+13M) | **-1** |
| p384_p/legendre | (p-1)/2 | addchain 0.4.0 search 396 | 396 | 396 (382S+14M) | +0 |
| p384_n/inv | p-2 | addchain 0.4.0 search 434, briansmith 433 | 433 | 430 (381S+49M) | **-3** |
| p384_n/sqrt | (p+1)/4 | addchain 0.4.0 search 431 | 431 | 424 (377S+47M) | **-7** |
| p384_n/isqrt | (p-3)/4 | addchain 0.4.0 search 431 | 431 | 426 (379S+47M) | **-5** |
| p384_n/legendre | (p-1)/2 | addchain 0.4.0 search 432 | 432 | 426 (380S+46M) | **-6** |
| p521_p/inv | p-2 | addchain 0.4.0 search 533 | 533 | 534 (520S+14M) | +1 |
| p521_p/sqrt | (p+1)/4 | addchain 0.4.0 search 519 | 519 | 519 (519S+0M) | +0 |
| p521_p/isqrt | (p-3)/4 | addchain 0.4.0 search 530 | 530 | 532 (518S+14M) | +2 |
| p521_p/legendre | (p-1)/2 | addchain 0.4.0 search 529 | 529 | 531 (519S+12M) | +2 |
| p521_n/inv | p-2 | addchain 0.4.0 search 583 | 583 | 578 (517S+61M) | **-5** |
| p521_n/legendre | (p-1)/2 | addchain 0.4.0 search 582 | 582 | 578 (516S+62M) | **-4** |
| p521_n/ts | (t-1)/2 | addchain 0.4.0 search 578 | 578 | 575 (513S+62M) | **-3** |
| p521_n/t | t | addchain 0.4.0 search 580 | 580 | 577 (515S+62M) | **-3** |
| secp256k1_p/inv | p-2 | addchain 0.4.0 search 270 | 270 | 270 (255S+15M) | +0 |
| secp256k1_p/sqrt | (p+1)/4 | addchain 0.4.0 search 266 | 266 | 266 (253S+13M) | +0 |
| secp256k1_p/isqrt | (p-3)/4 | addchain 0.4.0 search 267 | 267 | 267 (253S+14M) | +0 |
| secp256k1_p/legendre | (p-1)/2 | addchain 0.4.0 search 268 | 268 | 268 (254S+14M) | +0 |
| secp256k1_n/inv | p-2 | addchain 0.4.0 search 293, briansmith 290 | 290 | 291 (255S+36M) | +1 |
| secp256k1_n/legendre | (p-1)/2 | addchain 0.4.0 search 291 | 291 | 288 (252S+36M) | **-3** |
| secp256k1_n/ts | (t-1)/2 | addchain 0.4.0 search 285 | 285 | 283 (247S+36M) | **-2** |
| secp256k1_n/t | t | addchain 0.4.0 search 286 | 286 | 283 (247S+36M) | **-3** |
| bls12_381_p/inv | p-2 | addchain 0.4.0 search 450, blst 461 | 450 | 448 (380S+68M) | **-2** |
| bls12_381_p/sqrt | (p+1)/4 | addchain 0.4.0 search 449, gnark-crypto 449 | 449 | 446 (373S+73M) | **-3** |
| bls12_381_p/isqrt | (p-3)/4 | addchain 0.4.0 search 449, gnark-crypto 449, blst 458, constantine 449 | 449 | 446 (375S+71M) | **-3** |
| bls12_381_p/legendre | (p-1)/2 | addchain 0.4.0 search 449 | 449 | 448 (379S+69M) | **-1** |
| bls12_381_r/inv | p-2 | addchain 0.4.0 search 302 | 302 | 299 (253S+46M) | **-3** |
| bls12_381_r/legendre | (p-1)/2 | addchain 0.4.0 search 297 | 297 | 294 (252S+42M) | **-3** |
| bls12_381_r/ts | (t-1)/2 | addchain 0.4.0 search 264, gnark-crypto 264 | 264 | 262 (219S+43M) | **-2** |
| bls12_381_r/t | t | addchain 0.4.0 search 266 | 266 | 262 (219S+43M) | **-4** |
| bn254_p/inv | p-2 | addchain 0.4.0 search 303 | 303 | 302 (249S+53M) | **-1** |
| bn254_p/sqrt | (p+1)/4 | addchain 0.4.0 search 300, gnark-crypto 300 | 300 | 297 (249S+48M) | **-3** |
| bn254_p/isqrt | (p-3)/4 | addchain 0.4.0 search 301, gnark-crypto 301, constantine 301 | 301 | 297 (250S+47M) | **-4** |
| bn254_p/legendre | (p-1)/2 | addchain 0.4.0 search 302 | 302 | 300 (250S+50M) | **-2** |
| bn254_r/inv | p-2 | addchain 0.4.0 search 305 | 305 | 301 (250S+51M) | **-4** |
| bn254_r/legendre | (p-1)/2 | addchain 0.4.0 search 299 | 299 | 293 (249S+44M) | **-6** |
| bn254_r/ts | (t-1)/2 | addchain 0.4.0 search 270, gnark-crypto 270 | 270 | 266 (222S+44M) | **-4** |
| bn254_r/t | t | addchain 0.4.0 search 272 | 272 | 267 (222S+45M) | **-5** |
| pallas_p/inv | p-2 | addchain 0.4.0 search 283 | 283 | 281 (252S+29M) | **-2** |
| pallas_p/legendre | (p-1)/2 | addchain 0.4.0 search 276 | 276 | 275 (251S+24M) | **-1** |
| pallas_p/ts | (t-1)/2 | addchain 0.4.0 search 244 | 244 | 243 (219S+24M) | **-1** |
| pallas_p/t | t | addchain 0.4.0 search 245 | 245 | 244 (219S+25M) | **-1** |
| vesta_p/inv | p-2 | addchain 0.4.0 search 282 | 282 | 280 (251S+29M) | **-2** |
| vesta_p/legendre | (p-1)/2 | addchain 0.4.0 search 276 | 276 | 276 (250S+26M) | +0 |
| vesta_p/ts | (t-1)/2 | addchain 0.4.0 search 243 | 243 | 243 (218S+25M) | +0 |
| vesta_p/t | t | addchain 0.4.0 search 245 | 245 | 243 (219S+24M) | **-2** |
| goldilocks/inv | p-2 | addchain 0.4.0 search 72 | 72 | 72 (63S+9M) | +0 |
| goldilocks/legendre | (p-1)/2 | addchain 0.4.0 search 67 | 67 | 67 (62S+5M) | +0 |
| goldilocks/ts | (t-1)/2 | addchain 0.4.0 search 37, gnark-crypto 37 | 37 | 37 (30S+7M) | +0 |
| goldilocks/t | t | addchain 0.4.0 search 36 | 36 | 36 (31S+5M) | +0 |
| babybear/inv | p-2 | addchain 0.4.0 search 38 | 38 | 37 (29S+8M) | **-1** |
| babybear/legendre | (p-1)/2 | addchain 0.4.0 search 31 | 31 | 31 (29S+2M) | +0 |
| babybear/ts | (t-1)/2 | addchain 0.4.0 search 4, gnark-crypto 4 | 4 | 4 (1S+3M) | +0 |
| babybear/t | t | addchain 0.4.0 search 5 | 5 | 5 (3S+2M) | +0 |
| koalabear/inv | p-2 | addchain 0.4.0 search 36 | 36 | 36 (29S+7M) | +0 |
| koalabear/legendre | (p-1)/2 | addchain 0.4.0 search 33 | 33 | 33 (29S+4M) | +0 |
| koalabear/ts | (t-1)/2 | addchain 0.4.0 search 8, gnark-crypto 8 | 8 | 8 (5S+3M) | +0 |
| koalabear/t | t | addchain 0.4.0 search 10 | 10 | 10 (5S+5M) | +0 |
| mersenne31/inv | p-2 | addchain 0.4.0 search 37 | 37 | 38 (30S+8M) | +1 |
| mersenne31/sqrt | (p+1)/4 | addchain 0.4.0 search 29 | 29 | 29 (29S+0M) | +0 |
| mersenne31/isqrt | (p-3)/4 | addchain 0.4.0 search 35 | 35 | 35 (28S+7M) | +0 |
| mersenne31/legendre | (p-1)/2 | addchain 0.4.0 search 35 | 35 | 35 (29S+6M) | +0 |
| stark252/inv | p-2 | addchain 0.4.0 search 269 | 269 | 263 (250S+13M) | **-6** |
| stark252/legendre | (p-1)/2 | addchain 0.4.0 search 252 | 252 | 252 (250S+2M) | +0 |
| stark252/ts | (t-1)/2 | addchain 0.4.0 search 59, gnark-crypto 59 | 59 | 59 (58S+1M) | +0 |
| stark252/t | t | addchain 0.4.0 search 61 | 61 | 61 (59S+2M) | +0 |

Strict improvements over the best prior cost: 47

- curve25519_l/inv: 283 -> 281 (prior best by addchain 0.4.0 search)
- curve25519_l/sqrt38: 279 -> 277 (prior best by addchain 0.4.0 search)
- ed448_q/inv: 504 -> 498 (prior best by addchain 0.4.0 search)
- ed448_q/sqrt: 502 -> 497 (prior best by addchain 0.4.0 search)
- ed448_q/isqrt: 501 -> 497 (prior best by addchain 0.4.0 search)
- ed448_q/legendre: 503 -> 499 (prior best by addchain 0.4.0 search)
- p256_n/inv: 292 -> 289 (prior best by briansmith)
- p256_n/legendre: 293 -> 290 (prior best by addchain 0.4.0 search)
- p256_n/ts: 289 -> 284 (prior best by addchain 0.4.0 search)
- p256_n/t: 290 -> 285 (prior best by addchain 0.4.0 search)
- p384_p/sqrt: 395 -> 394 (prior best by addchain 0.4.0 search)
- p384_p/isqrt: 395 -> 394 (prior best by addchain 0.4.0 search)
- p384_n/inv: 433 -> 430 (prior best by briansmith)
- p384_n/sqrt: 431 -> 424 (prior best by addchain 0.4.0 search)
- p384_n/isqrt: 431 -> 426 (prior best by addchain 0.4.0 search)
- p384_n/legendre: 432 -> 426 (prior best by addchain 0.4.0 search)
- p521_n/inv: 583 -> 578 (prior best by addchain 0.4.0 search)
- p521_n/legendre: 582 -> 578 (prior best by addchain 0.4.0 search)
- p521_n/ts: 578 -> 575 (prior best by addchain 0.4.0 search)
- p521_n/t: 580 -> 577 (prior best by addchain 0.4.0 search)
- secp256k1_n/legendre: 291 -> 288 (prior best by addchain 0.4.0 search)
- secp256k1_n/ts: 285 -> 283 (prior best by addchain 0.4.0 search)
- secp256k1_n/t: 286 -> 283 (prior best by addchain 0.4.0 search)
- bls12_381_p/inv: 450 -> 448 (prior best by addchain 0.4.0 search)
- bls12_381_p/sqrt: 449 -> 446 (prior best by addchain 0.4.0 search, gnark-crypto)
- bls12_381_p/isqrt: 449 -> 446 (prior best by addchain 0.4.0 search, gnark-crypto, constantine)
- bls12_381_p/legendre: 449 -> 448 (prior best by addchain 0.4.0 search)
- bls12_381_r/inv: 302 -> 299 (prior best by addchain 0.4.0 search)
- bls12_381_r/legendre: 297 -> 294 (prior best by addchain 0.4.0 search)
- bls12_381_r/ts: 264 -> 262 (prior best by addchain 0.4.0 search, gnark-crypto)
- bls12_381_r/t: 266 -> 262 (prior best by addchain 0.4.0 search)
- bn254_p/inv: 303 -> 302 (prior best by addchain 0.4.0 search)
- bn254_p/sqrt: 300 -> 297 (prior best by addchain 0.4.0 search, gnark-crypto)
- bn254_p/isqrt: 301 -> 297 (prior best by addchain 0.4.0 search, gnark-crypto, constantine)
- bn254_p/legendre: 302 -> 300 (prior best by addchain 0.4.0 search)
- bn254_r/inv: 305 -> 301 (prior best by addchain 0.4.0 search)
- bn254_r/legendre: 299 -> 293 (prior best by addchain 0.4.0 search)
- bn254_r/ts: 270 -> 266 (prior best by addchain 0.4.0 search, gnark-crypto)
- bn254_r/t: 272 -> 267 (prior best by addchain 0.4.0 search)
- pallas_p/inv: 283 -> 281 (prior best by addchain 0.4.0 search)
- pallas_p/legendre: 276 -> 275 (prior best by addchain 0.4.0 search)
- pallas_p/ts: 244 -> 243 (prior best by addchain 0.4.0 search)
- pallas_p/t: 245 -> 244 (prior best by addchain 0.4.0 search)
- vesta_p/inv: 282 -> 280 (prior best by addchain 0.4.0 search)
- vesta_p/t: 245 -> 243 (prior best by addchain 0.4.0 search)
- babybear/inv: 38 -> 37 (prior best by addchain 0.4.0 search)
- stark252/inv: 269 -> 263 (prior best by addchain 0.4.0 search)
