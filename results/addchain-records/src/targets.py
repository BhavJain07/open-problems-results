"""Target primes and the fixed exponents that libraries compute with addition chains."""

PRIMES = {
    "curve25519_p": 2**255 - 19,
    "curve25519_l": 2**252 + 27742317777372353535851937790883648493,
    "ed448_p": 2**448 - 2**224 - 1,
    "ed448_q": 2**446 - 13818066809895115352007386748515426880336692474882178609894547503885,
    "p256_p": 2**256 - 2**224 + 2**192 + 2**96 - 1,
    "p256_n": 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551,
    "p384_p": 2**384 - 2**128 - 2**96 + 2**32 - 1,
    "p384_n": 0xffffffffffffffffffffffffffffffffffffffffffffffffc7634d81f4372ddf581a0db248b0a77aecec196accc52973,
    "p521_p": 2**521 - 1,
    "p521_n": 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409,
    "secp256k1_p": 2**256 - 2**32 - 977,
    "secp256k1_n": 0xfffffffffffffffffffffffffffffffebaaedce6af48a03bbfd25e8cd0364141,
    "bls12_381_p": 0x1a0111ea397fe69a4b1ba7b6434bacd764774b84f38512bf6730d2a0f6b0f6241eabfffeb153ffffb9feffffffffaaab,
    "bls12_381_r": 0x73eda753299d7d483339d80809a1d80553bda402fffe5bfeffffffff00000001,
    "bn254_p": 21888242871839275222246405745257275088696311157297823662689037894645226208583,
    "bn254_r": 21888242871839275222246405745257275088548364400416034343698204186575808495617,
    "pallas_p": 0x40000000000000000000000000000000224698fc094cf91b992d30ed00000001,
    "vesta_p": 0x40000000000000000000000000000000224698fc0994a8dd8c46eb2100000001,
    "goldilocks": 2**64 - 2**32 + 1,
    "babybear": 15 * 2**27 + 1,
    "koalabear": 2**31 - 2**24 + 1,
    "mersenne31": 2**31 - 1,
    "stark252": 2**251 + 17 * 2**192 + 1,
}


def two_adic(p):
    s, t = 0, p - 1
    while t % 2 == 0:
        s, t = s + 1, t // 2
    return s, t


def exponents():
    """Return dict name -> (prime_key, kind, exponent)."""
    out = {}
    for k, p in PRIMES.items():
        out[f"{k}/inv"] = (k, "p-2", p - 2)
        if p == 2**31 - 1 or p == 2**521 - 1:
            pass
        if p % 4 == 3:
            out[f"{k}/sqrt"] = (k, "(p+1)/4", (p + 1) // 4)
            out[f"{k}/isqrt"] = (k, "(p-3)/4", (p - 3) // 4)
        if p % 8 == 5:
            out[f"{k}/sqrt58"] = (k, "(p-5)/8", (p - 5) // 8)
            out[f"{k}/sqrt38"] = (k, "(p+3)/8", (p + 3) // 8)
        out[f"{k}/legendre"] = (k, "(p-1)/2", (p - 1) // 2)
        s, t = two_adic(p)
        if s >= 3:
            out[f"{k}/ts"] = (k, f"(t-1)/2, p-1=2^{s}*t", (t - 1) // 2)
            out[f"{k}/t"] = (k, f"t, p-1=2^{s}*t", t)
    return out


if __name__ == "__main__":
    from sympy import isprime
    for k, p in PRIMES.items():
        assert isprime(p), k
        print(f"{k:14s} bits={p.bit_length():3d} p%8={p%8} 2adic={two_adic(p)[0]}")
    for n, (k, kind, e) in exponents().items():
        print(f"{n:24s} {kind:22s} {hex(e)}")
