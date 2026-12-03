/* au_reduce.c -- AUDIT: independent decoder + reduction check (no code shared with scripts/).
 * Reads an UNCOMPRESSED smallsemi dataN.gl (upstream tarball), decodes the tables,
 * checks entry range + associativity, computes the lexicographically minimal
 * relabelled table (canonical form under isomorphism) of S and of S^op by brute force
 * over all n! permutations, and from these:
 *   - self-duality flag  (can(S) == can(S^op)),
 *   - checks that all canonical forms of R_n = {S} u {S^op : not self-dual} are distinct
 *     (=> library entries pairwise non-isomorphic and non-anti-isomorphic, and the list
 *      R_n is irredundant up to isomorphism), and reports |L_n|, #selfdual, |R_n|.
 * Output: <out>.tables (N*n*n bytes, table[i*n+j] = i*j, 0-based), <out>.sd (N bytes).
 * Usage: au_reduce data.gl n outprefix [threads]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <pthread.h>

static int n, N, NP, nth = 3;
static uint8_t *Tb;        /* N*n*n */
static uint8_t perms[5040][8], invp[5040][8];
static uint8_t *canS, *canO, *sd;   /* N*n*n each */

static void gen_perms(void) {
    int a[8]; for (int i = 0; i < n; i++) a[i] = i;
    NP = 0;
    /* lexicographic next_permutation */
    for (;;) {
        for (int i = 0; i < n; i++) { perms[NP][i] = a[i]; invp[NP][a[i]] = i; }
        NP++;
        int i = n - 2; while (i >= 0 && a[i] > a[i+1]) i--;
        if (i < 0) break;
        int j = n - 1; while (a[j] < a[i]) j--;
        int t = a[i]; a[i] = a[j]; a[j] = t;
        for (int l = i+1, r = n-1; l < r; l++, r--) { t = a[l]; a[l] = a[r]; a[r] = t; }
    }
}
/* canonical form: min over p of U, U[i][j] = p[ t[q i][q j] ], q = p^{-1} */
static void canon(const uint8_t *t, int transpose, uint8_t *best) {
    int have = 0; uint8_t U[64];
    for (int pi = 0; pi < NP; pi++) {
        const uint8_t *p = perms[pi], *q = invp[pi];
        int state = have ? 0 : -1; /* 0 = equal so far, -1 = smaller */
        int k = 0, abort_ = 0;
        for (int i = 0; i < n && !abort_; i++) for (int j = 0; j < n; j++, k++) {
            int a = q[i], b = q[j];
            uint8_t v = p[transpose ? t[b*n+a] : t[a*n+b]];
            U[k] = v;
            if (state == 0) { if (v > best[k]) { abort_ = 1; break; } if (v < best[k]) state = -1; }
        }
        if (!abort_ && state == -1) { memcpy(best, U, n*n); have = 1; }
    }
}
static void *worker(void *arg) {
    long id = (long)arg;
    for (int k = id; k < N; k += nth) {
        const uint8_t *t = Tb + (size_t)k*n*n;
        canon(t, 0, canS + (size_t)k*n*n);
        canon(t, 1, canO + (size_t)k*n*n);
        sd[k] = memcmp(canS + (size_t)k*n*n, canO + (size_t)k*n*n, n*n) == 0;
    }
    return NULL;
}
static int nn;
static int cmpc(const void *a, const void *b) { return memcmp(a, b, nn); }

int main(int argc, char **argv) {
    if (argc < 4) return 1;
    n = atoi(argv[2]); if (argc > 4) nth = atoi(argv[4]); nn = n*n;
    FILE *f = fopen(argv[1], "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f);
    char *buf = malloc(sz + 1); if (fread(buf, 1, sz, f) != (size_t)sz) return 1; buf[sz] = 0; fclose(f);
    /* split lines */
    char **lines = malloc(sizeof(char*) * 128); int nl = 0;
    char *s = buf;
    while (*s) { char *e = strchr(s, '\n'); if (e) *e = 0; if (*s) lines[nl++] = s; if (!e) break; s = e + 1; }
    if (lines[0][0] != '#') { fprintf(stderr, "no header\n"); return 2; }
    if (nl - 1 != n*n - 1) { fprintf(stderr, "line count %d\n", nl - 1); return 2; }
    N = strlen(lines[1]);
    for (int i = 1; i < nl; i++) if ((int)strlen(lines[i]) != N) { fprintf(stderr, "len mismatch\n"); return 2; }
    Tb = calloc((size_t)N*n*n, 1);
    for (int k = 0; k < N; k++) {
        uint8_t *t = Tb + (size_t)k*n*n; t[0] = 0;
        for (int i = 1; i < n*n; i++) {
            int v = lines[i][k] - '0';
            if (v < 0 || v >= n) { fprintf(stderr, "range k=%d\n", k); return 2; }
            t[i] = v;
        }
        for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) for (int z = 0; z < n; z++)
            if (t[t[x*n+y]*n+z] != t[x*n+t[y*n+z]]) { fprintf(stderr, "nonassoc k=%d\n", k); return 2; }
    }
    gen_perms();
    canS = malloc((size_t)N*n*n); canO = malloc((size_t)N*n*n); sd = calloc(N, 1);
    pthread_t th[8];
    for (long i = 0; i < nth; i++) pthread_create(&th[i], NULL, worker, (void*)i);
    for (int i = 0; i < nth; i++) pthread_join(th[i], NULL);
    int nsd = 0; for (int k = 0; k < N; k++) nsd += sd[k];
    size_t NR = 0; uint8_t *all = malloc((size_t)2*N*n*n);
    for (int k = 0; k < N; k++) {
        memcpy(all + NR*nn, canS + (size_t)k*nn, nn); NR++;
        if (!sd[k]) { memcpy(all + NR*nn, canO + (size_t)k*nn, nn); NR++; }
    }
    qsort(all, NR, nn, cmpc);
    long dup = 0; for (size_t i = 1; i < NR; i++) if (memcmp(all + i*nn, all + (i-1)*nn, nn) == 0) dup++;
    printf("n=%d library=%d selfdual=%d R_n=%zu duplicates_up_to_iso=%ld\n", n, N, nsd, NR, dup);
    char fn[512];
    snprintf(fn, sizeof fn, "%s.tables", argv[3]); f = fopen(fn, "wb"); fwrite(Tb, 1, (size_t)N*n*n, f); fclose(f);
    snprintf(fn, sizeof fn, "%s.sd", argv[3]); f = fopen(fn, "wb"); fwrite(sd, 1, N, f); fclose(f);
    return dup ? 3 : 0;
}
