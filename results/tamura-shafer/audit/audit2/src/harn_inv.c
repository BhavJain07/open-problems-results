/* harn_inv: equivariance test of the ord8 invariants (A8: a8_inv.c invariant(); B8: b8_inv.c build()+profile_inv())
 * under (i) random relabellings of S, (ii) arbitrary random relabellings of P(S) (all 255 elements, 0 fixed).
 * The authors' code is included verbatim (A8 copy differs only by a hook call after building P). */
#include "../work/a8_inv_hooked.c"
#define main b8_main
#define rotl b8_rotl
#define F b8_F
#define G3 b8_G3
#define C b8_C
#define tab b8tab
#include "../../../ord8/src/b8_inv.c"
#undef main
#undef tab
static uint64_t rs = 99991; static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static int SIG[256];
static void mkperm(void) { SIG[0] = 0; for (int i = 1; i < 256; i++) SIG[i] = i; for (int i = 255; i > 1; i--) { int j = 1 + rnd() % i; int x = SIG[i]; SIG[i] = SIG[j]; SIG[j] = x; } }
static int NEG;
static void scr(uint8_t P[256][256]) { if (NEG) { P[3][5] = P[5][3] == P[3][5] ? P[6][6] : P[5][3]; P[7][9] = P[9][7]; } static uint8_t Q2[256][256]; for (int X = 0; X < 256; X++) for (int Y = 0; Y < 256; Y++) Q2[SIG[X]][SIG[Y]] = SIG[P[X][Y]]; memcpy(P, Q2, sizeof Q2); }
static void unpack(const uint8_t *pk, uint8_t t[64]) { for (int a = 0; a < 64; a++) { int bit = 3*a; uint32_t v = pk[bit >> 3] >> (bit & 7); if ((bit & 7) > 5) v |= (uint32_t)pk[(bit >> 3) + 1] << (8 - (bit & 7)); t[a] = v & 7; } }
int main(int argc, char **argv) {
    long N = 0; uint8_t *tab = NULL;
    for (int i = 1; i <= 2; i++) { FILE *f = fopen(argv[i], "rb"); fseek(f, 0, SEEK_END); long k = ftell(f) / 24; rewind(f); tab = realloc(tab, (N + k) * 24); if (fread(tab + 24*N, 24, k, f) != (size_t)k) return 1; fclose(f); N += k; }
    NEG = argc > 4; long ns = atol(argv[3]), failA = 0, failB = 0, tests = 0;
    for (long s = 0; s < ns; s++) {
        long g = rnd() % N; uint8_t t[64], u[64]; unpack(tab + 24*g, t);
        for (int op = 0; op < 2; op++) {
            uint8_t T0[64]; for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) T0[x*8+y] = op ? t[y*8+x] : t[x*8+y];
            uint64_t h0, l0, h1, l1, a0, b0, a1, b1;
            A8HOOK = 0; invariant(T0, &h0, &l0);
            for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) b8tab[x][y] = T0[x*8+y];
            build(); profile_inv(&a0, &b0);
            for (int rep = 0; rep < 3; rep++) {
                /* (i) relabel S */
                int p[8]; for (int i = 0; i < 8; i++) p[i] = i; for (int i = 7; i > 0; i--) { int j = rnd() % (i + 1); int x = p[i]; p[i] = p[j]; p[j] = x; }
                for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) u[p[x]*8+p[y]] = p[T0[x*8+y]];
                A8HOOK = 0; invariant(u, &h1, &l1); if (h1 != h0 || l1 != l0) { failA++; printf("A8 not invariant (S-relabel) g=%ld\n", g); }
                for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) b8tab[x][y] = u[x*8+y];
                build(); profile_inv(&a1, &b1); if (a1 != a0 || b1 != b0) { failB++; printf("B8 not invariant (S-relabel) g=%ld\n", g); }
                /* (ii) arbitrary relabelling of P(S) */
                mkperm(); A8HOOK = scr; invariant(T0, &h1, &l1); A8HOOK = 0; if (h1 != h0 || l1 != l0) { failA++; printf("A8 not invariant (P-relabel) g=%ld\n", g); }
                for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) b8tab[x][y] = T0[x*8+y];
                build(); mkperm(); scr(PP); profile_inv(&a1, &b1); if (a1 != a0 || b1 != b0) { failB++; printf("B8 not invariant (P-relabel) g=%ld\n", g); }
                tests++;
            }
        }
    }
    printf("equivariance: objects*reps=%ld  A8 failures=%ld  B8 failures=%ld\n", tests, failA, failB);
    return 0;
}
