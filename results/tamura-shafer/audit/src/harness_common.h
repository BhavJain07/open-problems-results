/* AUDIT harness: test an invariant/iso routine of the original programs under random
 * relabellings of P(S) (arbitrary permutation of all 2^n-1 elements) and under P(sigma S).
 * Defines: hz_load(), hz_rand(), hz_relabelP(), hz_relabelS(), hz_P() using our OWN P builder. */
#include <time.h>
static uint8_t *HZ_T; static int HZ_N, HZ_n, HZ_M; static uint8_t *HZ_SD;
static uint64_t hz_s = 0x2545F4914F6CDD1Dull;
static uint64_t hz_rand(void) { hz_s ^= hz_s << 13; hz_s ^= hz_s >> 7; hz_s ^= hz_s << 17; return hz_s; }
static void hz_load(const char *tf, const char *sdf, int nn) {
    HZ_n = nn; HZ_M = (1 << nn) - 1;
    FILE *f = fopen(tf, "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f);
    HZ_T = malloc(sz); if (fread(HZ_T, 1, sz, f) != (size_t)sz) exit(1); fclose(f); HZ_N = sz / (nn*nn);
    f = fopen(sdf, "rb"); HZ_SD = malloc(HZ_N); if (fread(HZ_SD, 1, HZ_N, f) != (size_t)HZ_N) exit(1); fclose(f);
}
static void hz_P(const uint8_t *t, int op, uint8_t *P) { /* own builder: P[(A-1)M+(B-1)] = AB - 1 */
    int n = HZ_n, M = HZ_M;
    for (int A = 1; A <= M; A++) for (int B = 1; B <= M; B++) { unsigned r = 0;
        for (int a = 0; a < n; a++) for (int b = 0; b < n; b++) if ((A >> a & 1) && (B >> b & 1)) r |= 1u << (op ? t[b*n+a] : t[a*n+b]);
        P[(A-1)*M + (B-1)] = r - 1; }
}
static void hz_relabelP(const uint8_t *P, uint8_t *Q) {
    int M = HZ_M, pi[256]; for (int i = 0; i < M; i++) pi[i] = i;
    for (int i = M-1; i > 0; i--) { int j = hz_rand() % (i+1); int t = pi[i]; pi[i] = pi[j]; pi[j] = t; }
    for (int a = 0; a < M; a++) for (int b = 0; b < M; b++) Q[pi[a]*M + pi[b]] = pi[P[a*M+b]];
}
static void hz_relabelS(const uint8_t *t, uint8_t *t2) {
    int n = HZ_n, s[8]; for (int i = 0; i < n; i++) s[i] = i;
    for (int i = n-1; i > 0; i--) { int j = hz_rand() % (i+1); int x = s[i]; s[i] = s[j]; s[j] = x; }
    for (int a = 0; a < n; a++) for (int b = 0; b < n; b++) t2[s[a]*n + s[b]] = s[t[a*n+b]];
}
