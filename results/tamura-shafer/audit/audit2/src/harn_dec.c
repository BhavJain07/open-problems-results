/* harn_dec: positive controls for the ord8 exact deciders, with ARBITRARY relabellings of P(S).
 * -DUSE_B8: B8's P_iso() (b8_exact.c verbatim).  -DUSE_A8: A8's wl_distinguish()+canon_col()+aresame_sg (a8_exact.c verbatim). */
#define main their_main
#ifdef USE_B8
#include "../../../ord8/src/b8_exact.c"
#else
#include "../../../ord8/src/a8_exact.c"
#endif
#undef main
static uint64_t rs2 = 4242; static uint64_t rnd2(void) { rs2 ^= rs2 << 13; rs2 ^= rs2 >> 7; rs2 ^= rs2 << 17; return rs2; }
static void unpack2(const uint8_t *pk, uint8_t t[64]) { for (int a = 0; a < 64; a++) { int bit = 3*a; uint32_t v = pk[bit >> 3] >> (bit & 7); if ((bit & 7) > 5) v |= (uint32_t)pk[(bit >> 3) + 1] << (8 - (bit & 7)); t[a] = v & 7; } }
static void mkP(const uint8_t t[64], uint8_t P[256][256]) { for (int X = 0; X < 256; X++) for (int Y = 0; Y < 256; Y++) { int r = 0; for (int x = 0; x < 8; x++) if (X >> x & 1) for (int y = 0; y < 8; y++) if (Y >> y & 1) r |= 1 << t[x*8+y]; P[X][Y] = r; } }
static void scr2(uint8_t P[256][256], uint8_t O[256][256]) { int s[256]; s[0] = 0; for (int i = 1; i < 256; i++) s[i] = i; for (int i = 255; i > 1; i--) { int j = 1 + rnd2() % i; int x = s[i]; s[i] = s[j]; s[j] = x; } for (int X = 0; X < 256; X++) for (int Y = 0; Y < 256; Y++) O[s[X]][s[Y]] = s[P[X][Y]]; }
static int decide_their(void) {
#ifdef USE_B8
    return P_iso();
#else
    if (wl_distinguish()) return 0; sparsegraph c1, c2; SG_INIT(c1); SG_INIT(c2); canon_col(PA, colA, &c1); canon_col(PB, colB, &c2); int r = aresame_sg(&c1, &c2); SG_FREE(c1); SG_FREE(c2); return r;
#endif
}
#ifdef USE_B8
#define XA A
#define XB B
#else
#define XA PA
#define XB PB
#endif
int main(int argc, char **argv) {
    long N = 0; uint8_t *tb = NULL;
    for (int i = 1; i <= 2; i++) { FILE *f = fopen(argv[i], "rb"); fseek(f, 0, SEEK_END); long k = ftell(f) / 24; rewind(f); tb = realloc(tb, (N + k) * 24); if (fread(tb + 24*N, 24, k, f) != (size_t)k) return 1; fclose(f); N += k; }
    long ns = atol(argv[3]), ok = 0, bad = 0, sdt = 0; static uint8_t tmp[256][256];
    const char *sdfile = argc > 4 ? argv[4] : NULL; long *sdl = NULL, nsd = 0;
    if (sdfile) { FILE *f = fopen(sdfile, "r"); long v; sdl = malloc(sizeof(long) * 400000); while (fscanf(f, "%ld", &v) == 1) sdl[nsd++] = v; fclose(f); }
    for (long s = 0; s < ns; s++) {
        uint8_t t[64], u[64]; int sdmode = sdl && (s & 1);
        long g = sdmode ? sdl[rnd2() % nsd] : (long)(rnd2() % N); unpack2(tb + 24*g, t);
        int null = 1; for (int i = 0; i < 64; i++) if (t[i] != t[0]) null = 0; if (null) continue;
        for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) u[x*8+y] = t[y*8+x];
        mkP(t, XA); mkP(sdmode ? u : t, tmp); scr2(tmp, XB);
        int r = decide_their(); if (r) ok++; else { bad++; printf("DECIDER MISSED ISOMORPHISM g=%ld sdmode=%d\n", g, sdmode); } sdt += sdmode; fflush(stdout);
    }
    printf("their decider on planted isomorphic pairs (arbitrary P-relabelling): found=%ld missed=%ld (of which P(S) vs P(S^op), S self-dual: %ld)\n", ok, bad, sdt);
    return 0;
}
