/* a8_inv.c -- Program A8, pass 1.  For every stored order-8 semigroup S (Smallsemi data8, i.e. all
 * non-3-nilpotent semigroups of order 8 up to iso + anti-iso, plus the null semigroup which is skipped)
 * and for both S and S^op, build P(S) (255 elements) and compute a 128-bit isomorphism invariant of
 * P(S) as an abstract semigroup.  Hashes are only ever summed over multisets, so the invariant is
 * exactly isomorphism-invariant; collisions only merge buckets.
 * Features of X: X^2 = X, index and period of X, #{Y: XY=X}, #{Y: YX=X}, #{Y: XY=Y}, #{Y: YX=Y},
 * #{Y: XY=YX}, #{(Y,Z): YZ=X}, #{Y: Y^2=X}; then one refinement round
 * c1(X) = H(c0(X), sum_Y g(c0(Y), c0(XY), c0(YX))).  inv = (sum_X h1(c1 X), sum_X h2(c1 X)).
 * Output: binary records {uint64 hi, uint64 lo, uint32 gidx, uint8 op, 3 pad} (24 bytes).
 * Usage: a8_inv <datadir> <diag_index> <file_first> <file_last> <out.bin> */
#include "dec8.h"
static inline uint64_t mix(uint64_t z) { z += 0x9e3779b97f4a7c15ULL; z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL; return z ^ (z >> 31); }
static uint8_t PR[256][256], lx[8][256];
static FILE *out; static long nobj = 0, skipped = 0;
typedef struct { uint64_t hi, lo; uint32_t g; uint8_t op, pad[3]; } rec_t;
static void invariant(const uint8_t *T, uint64_t *hi, uint64_t *lo) {
    for (int x = 0; x < 8; x++) { lx[x][0] = 0; for (int m = 1; m < 256; m++) lx[x][m] = lx[x][m & (m-1)] | (uint8_t)(1u << T[x*8 + __builtin_ctz(m)]); }
    for (int Y = 0; Y < 256; Y++) PR[0][Y] = 0;
    for (int X = 1; X < 256; X++) { const uint8_t *a = PR[X & (X-1)], *b = lx[__builtin_ctz(X)]; uint8_t *r = PR[X]; for (int Y = 0; Y < 256; Y++) r[Y] = a[Y] | b[Y]; }
    int cL[256] = {0}, cR[256] = {0}, cLY[256] = {0}, cRY[256] = {0}, cm[256] = {0}, pre[256] = {0}, sq[256] = {0};
    for (int X = 1; X < 256; X++) for (int Y = 1; Y < 256; Y++) {
        int v = PR[X][Y], w = PR[Y][X];
        cL[X] += v == X; cLY[X] += v == Y; cR[X] += w == X; cRY[X] += w == Y; cm[X] += v == w; pre[v]++;
    }
    for (int X = 1; X < 256; X++) sq[PR[X][X]]++;
    uint64_t c0[256], c1[256];
    for (int X = 1; X < 256; X++) {
        /* index and period of X in the monogenic subsemigroup */
        int seen[256]; memset(seen, 0, sizeof seen); int p = X, k = 1; while (!seen[p]) { seen[p] = k++; p = PR[p][X]; }
        int index = seen[p], period = k - seen[p];
        uint64_t h = mix(((uint64_t)index << 8 | period) ^ ((uint64_t)(PR[X][X] == X) << 20));
        h = mix(h ^ ((uint64_t)cL[X] | (uint64_t)cR[X] << 16 | (uint64_t)cLY[X] << 32 | (uint64_t)cRY[X] << 48));
        h = mix(h ^ ((uint64_t)cm[X] | (uint64_t)pre[X] << 16 | (uint64_t)sq[X] << 40));
        c0[X] = h;
    }
    for (int X = 1; X < 256; X++) {
        uint64_t s = 0;
        for (int Y = 1; Y < 256; Y++) s += mix(c0[Y] ^ (c0[PR[X][Y]] * 0x2545F4914F6CDD1DULL) ^ (c0[PR[Y][X]] * 0x9E3779B97F4A7C15ULL + 0x632BE59BD9B4E019ULL));
        c1[X] = mix(c0[X] ^ mix(s));
    }
    uint64_t a = 0, b = 0; for (int X = 1; X < 256; X++) { a += mix(c1[X] ^ 0x5851F42D4C957F2DULL); b += mix(c1[X] * 0xD1342543DE82EF95ULL + 1); }
    *hi = a; *lo = b;
}
static void cb(long g, const uint8_t *t) {
    int null = 1; for (int i = 1; i < 64; i++) if (t[i] != t[0]) null = 0;
    if (null) { skipped++; return; }
    uint8_t T[64];
    for (int op = 0; op < 2; op++) {
        for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) T[x*8+y] = op ? t[y*8+x] : t[x*8+y];
        rec_t r; memset(&r, 0, sizeof r); invariant(T, &r.hi, &r.lo); r.g = (uint32_t)g; r.op = op;
        fwrite(&r, sizeof r, 1, out); nobj++;
    }
    if ((g & 0xfffff) == 0) { fprintf(stderr, "gidx %ld objects %ld\n", g, nobj); }
}
int main(int argc, char **argv) {
    out = fopen(argv[5], "wb"); if (!out) { perror(argv[5]); return 1; }
    long tot = dec8_run(argv[1], argv[2], atoi(argv[3]), atoi(argv[4]), cb);
    fclose(out);
    printf("files %s..%s decoded=%ld objects=%ld skipped_null=%ld\n", argv[3], argv[4], tot, nobj, skipped);
    return 0;
}
