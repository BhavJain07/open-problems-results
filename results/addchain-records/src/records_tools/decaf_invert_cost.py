"""Simulate libdecaf scalar_invert (sliding window, SCALAR_WINDOW_BITS=3) as exponent arithmetic; count ops
excluding the Montgomery-conversion multiplications (to-Montgomery input mul and final demontgomerize)."""
q = 2**446 - 13818066809895115352007386748515426880336692474882178609894547503885
B = 3; LAST = (1 << B) - 1; NB = 446
e = q - 2
S = 0; M = 1 + LAST  # precmp[LAST] = a^2 (a montmul used as squaring) + LAST table muls
out = None; residue = trailing = 0; started = False
for i in range(NB - 1, -B - 1, -1):
    if started: out *= 2; S += 1
    bit = (e >> i) & 1 if i >= 0 else 0
    residue = (residue << 1) | bit
    if residue >> B:
        trailing, residue = residue, 0
    if trailing > 0 and (trailing & ((1 << B) - 1)) == 0:
        d = 2 * (trailing >> (B + 1)) + 1
        if started: out += d; M += 1
        else: out = d; started = True
        trailing = 0
    trailing <<= 1
assert out == e, (hex(out), hex(e))
print("libdecaf scalar_invert: exponent ok; ops (table build counted as M, incl. a^2) =", S, "+", M, "=", S + M)
