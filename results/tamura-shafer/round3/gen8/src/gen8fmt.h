/* gen8fmt.h -- binary stream format of gen8 (3-nilpotent semigroups, one per class).
 *
 * A 3-nilpotent semigroup S (S^3 = {z}) is stored through its "core table": let
 *   B = S^2 (contains z), D = S \ S^2, and A = {x in D : x has a non-z entry in its row or column}
 * (A = the non-annihilators, N = Ann(S) = S \ A ⊇ B).  Products are A x A -> B, everything else is z.
 * The core table is the a x a matrix c[x][y] in {0..s-1} (0 = z, 1..s-1 = the non-zero elements of
 * S^2), a = |A|, s = |S^2|; every value 1..s-1 occurs, every x in A has a non-zero entry in its row or
 * column.  The remaining n - a - s elements are isolated annihilators (zero row and column, not in S^2).
 *
 * File = 32-byte header + records.
 *   header: bytes 0..7  magic "TS3NIL1\0"
 *           byte 8 n, 9 a, 10 s, 11 anti (1: one representative per class up to isomorphism AND
 *           anti-isomorphism; 0: up to isomorphism only), 12 filter (0 = all classes, 1 = only classes
 *           with a split support class), 13 part index r, 14 number of parts M (r/M partition of the
 *           search tree; 0/1 = whole stratum), 15..31 zero.
 *   record: uint64 little-endian, code = sum_{x,y<a} c[x][y] * s^(x*a + y)   (row-major, base s).
 *   Every record is the canonical (lex-min, see README) representative of its class.
 *
 * ts3_expand() gives the full n x n Cayley table with the element numbering used by round3/src/lfc3.c
 * ("rand" mode): 0..a-1 = A, a = zero z, a+1..a+s-1 = non-zero elements of S^2, a+s..n-1 isolated.
 */
#ifndef GEN8FMT_H
#define GEN8FMT_H
#include <stdint.h>
#include <string.h>

typedef struct { char magic[8]; uint8_t n, a, s, anti, filter, part, nparts, pad[17]; } ts3_header;

static inline void ts3_make_header(ts3_header *h, int n, int a, int s, int anti, int filter, int part, int nparts) {
    memset(h, 0, sizeof *h); memcpy(h->magic, "TS3NIL1", 8);
    h->n = n; h->a = a; h->s = s; h->anti = anti; h->filter = filter; h->part = part; h->nparts = nparts;
}
static inline uint64_t ts3_pack(const uint8_t c[8][8], int a, int s) {
    uint64_t code = 0;
    for (int x = a - 1; x >= 0; x--) for (int y = a - 1; y >= 0; y--) code = code * s + c[x][y];
    return code;
}
static inline void ts3_unpack(uint64_t code, int a, int s, uint8_t c[8][8]) {
    for (int x = 0; x < a; x++) for (int y = 0; y < a; y++) { c[x][y] = code % s; code /= s; }
}
static inline void ts3_expand(uint64_t code, int n, int a, int s, uint8_t T[8][8]) {
    uint8_t c[8][8]; ts3_unpack(code, a, s, c);
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) T[x][y] = a;          /* zero = a */
    for (int x = 0; x < a; x++) for (int y = 0; y < a; y++) T[x][y] = c[x][y] ? a + c[x][y] : a;
}
#endif
