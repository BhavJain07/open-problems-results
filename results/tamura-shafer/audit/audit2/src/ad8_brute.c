/* ad8_brute: random sample of entries; brute-force canonical forms over all 8! bijections for S and S^op;
 * compare self-duality verdict with the refined canonical form; check refined & brute forms are invariant
 * under random relabellings; check brute forms of sampled entries pairwise distinct (except S vs S^op when self-dual).
 * Usage: ad8_brute tabA tabB nsample seed */
#include "ad8_common.h"
static void unpack(const uint8_t pk[24], uint8_t t[8][8]) { for (int a = 0; a < 64; a++) { int bit = 3*a; uint32_t v = pk[bit >> 3] >> (bit & 7); if ((bit & 7) > 5) v |= (uint32_t)pk[(bit >> 3) + 1] << (8 - (bit & 7)); t[a >> 3][a & 7] = v & 7; } }
static uint64_t rs = 88172645463325252ULL; static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static void relabel(const uint8_t t[8][8], uint8_t u[8][8]) { int p[8]; for (int i = 0; i < 8; i++) p[i] = i; for (int i = 7; i > 0; i--) { int j = rnd() % (i + 1); int x = p[i]; p[i] = p[j]; p[j] = x; } for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) u[p[x]][p[y]] = p[t[x][y]]; }
static int c64(const void *a, const void *b) { return memcmp(a, b, 64); }
int main(int argc, char **argv) {
    long N = 0; uint8_t *tab = NULL;
    for (int i = 1; i <= 2; i++) { FILE *f = fopen(argv[i], "rb"); fseek(f, 0, SEEK_END); long k = ftell(f) / 24; rewind(f); tab = realloc(tab, (N + k) * 24); if (fread(tab + 24*N, 24, k, f) != (size_t)k) return 1; fclose(f); N += k; }
    long ns = atol(argv[3]); rs ^= strtoull(argv[4], 0, 10) * 0x9E3779B97F4A7C15ULL;
    uint8_t (*bf)[64] = malloc(ns * 2 * 64); long nb = 0, sdb = 0, sdr = 0, disagree = 0, ref_noninv = 0, br_noninv = 0, sel = 0;
    for (long s = 0; s < ns; s++) {
        long g = rnd() % N; uint8_t t[8][8], u[8][8], r[8][8];
        unpack(tab + 24*g, t);
        int null = 1; for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) if (t[x][y] != t[0][0]) null = 0; if (null) continue;
        sel++;
        transpose8(t, u);
        cf_t A = canon8_brute(t), B = canon8_brute(u), a = canon8(t), b = canon8(u);
        int sdB = !memcmp(A.v, B.v, 64), sdR = !memcmp(a.v, b.v, 64); sdb += sdB; sdr += sdR; if (sdB != sdR) { disagree++; printf("DISAGREE g=%ld\n", g); }
        for (int k = 0; k < 2; k++) { relabel(k ? u : t, r); cf_t c = canon8(r); if (memcmp(c.v, (k ? b : a).v, 64)) { ref_noninv++; printf("REFINED NOT INVARIANT g=%ld\n", g); } }
        if (s < 2000) { relabel(t, r); cf_t c = canon8_brute(r); if (memcmp(c.v, A.v, 64)) { br_noninv++; printf("BRUTE NOT INVARIANT g=%ld\n", g); } }
        memcpy(bf[nb++], A.v, 64); if (!sdB) memcpy(bf[nb++], B.v, 64);
    }
    /* duplicates among sampled classes come only from sampling the same entry twice: count distinct gidx-free */
    qsort(bf, nb, 64, c64); long d = 0; for (long i = 0; i < nb; i++) if (!i || memcmp(bf[i-1], bf[i], 64)) d++;
    printf("sampled=%ld brute_selfdual=%ld refined_selfdual=%ld disagreements=%ld refined_noninvariant=%ld brute_noninvariant=%ld brute_class_forms=%ld distinct=%ld\n", sel, sdb, sdr, disagree, ref_noninv, br_noninv, nb, d);
    return 0;
}
