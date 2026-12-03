/* ts_main.c -- primary pipeline for the Tamura-Shafer check at order n.
 *
 * Input : tables file (N records of n*n uint8, 0-based Cayley tables, one per
 *         semigroup up to isomorphism AND anti-isomorphism: smallsemi data).
 * Steps :
 *   1. verify associativity of each table;
 *   2. decide self-duality (S ~= S^op) by exhaustive search for an
 *      anti-automorphism; every anti-isomorphism found is re-verified;
 *   3. object list = {S_k} U {S_k^op : S_k not self-dual}; this is a complete,
 *      irredundant list of semigroups of order n up to isomorphism;
 *   4. for every object build P(S) (2^n - 1 elements) and compute an
 *      isomorphism invariant of the abstract semigroup P(S): a colour-refinement
 *      (1-dim Weisfeiler-Leman on the Cayley table) hash;
 *   5. write (inv, k, op) records, sorted by inv; report collision groups.
 * Usage : ts_main <tables.bin> <n> <out_prefix> [threads]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>

static int n, N, M; /* M = 2^n - 1 */
static uint8_t *T;  /* N*n*n */
static uint8_t *selfdual;

typedef struct { uint64_t inv; uint32_t k; uint32_t op; } rec_t;
static rec_t *R; static int NR;

static inline uint64_t mix64(uint64_t z) {
    z += 0x9e3779b97f4a7c15ULL;
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

static int assoc(const uint8_t *t) {
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) for (int z = 0; z < n; z++)
        if (t[t[x*n+y]*n+z] != t[x*n+t[y*n+z]]) return 0;
    return 1;
}

/* anti-automorphism search: sigma(x*y) = sigma(y)*sigma(x) */
static int sg[8], used[8];
static int anti_ok_partial(const uint8_t *t, int upto) {
    for (int x = 0; x <= upto; x++) for (int y = 0; y <= upto; y++) {
        int p = t[x*n+y];
        if (p <= upto) { if (sg[p] != t[sg[y]*n+sg[x]]) return 0; }
    }
    return 1;
}
static int anti_dfs(const uint8_t *t, int i) {
    if (i == n) return 1;
    for (int v = 0; v < n; v++) if (!used[v]) {
        used[v] = 1; sg[i] = v;
        if (anti_ok_partial(t, i) && anti_dfs(t, i+1)) return 1;
        used[v] = 0;
    }
    return 0;
}
static int is_selfdual(const uint8_t *t) {
    memset(used, 0, sizeof used);
    if (!anti_dfs(t, 0)) return 0;
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++)
        if (sg[t[x*n+y]] != t[sg[y]*n+sg[x]]) { fprintf(stderr, "anti verify fail\n"); exit(2); }
    return 1;
}

/* Build P(S): elements are masks 1..M, stored index = mask-1. P[(A-1)*M + (B-1)] = mask(AB) */
static void build_P(const uint8_t *t, int op, uint8_t *P) {
    static __thread uint8_t row[8][256]; /* row[a][B] = mask of {a}B */
    for (int a = 0; a < n; a++) {
        row[a][0] = 0;
        for (int B = 1; B <= M; B++) {
            int low = __builtin_ctz(B);
            int prod = op ? t[low*n+a] : t[a*n+low];
            row[a][B] = row[a][B & (B-1)] | (uint8_t)(1u << prod);
        }
    }
    static __thread uint8_t full[256][256];
    for (int B = 1; B <= M; B++) full[0][B] = 0;
    for (int A = 1; A <= M; A++) {
        int low = __builtin_ctz(A); int rest = A & (A-1);
        for (int B = 1; B <= M; B++) full[A][B] = full[rest][B] | row[low][B];
    }
    for (int A = 1; A <= M; A++) for (int B = 1; B <= M; B++) P[(A-1)*M + (B-1)] = full[A][B] - 1;
}

static int ndistinct(const uint64_t *c, int m) {
    uint64_t tmp[256]; memcpy(tmp, c, m*sizeof(uint64_t));
    /* insertion sort, m <= 255 */
    for (int i = 1; i < m; i++) { uint64_t v = tmp[i]; int j = i-1; while (j >= 0 && tmp[j] > v) { tmp[j+1] = tmp[j]; j--; } tmp[j+1] = v; }
    int d = 1; for (int i = 1; i < m; i++) if (tmp[i] != tmp[i-1]) d++;
    return d;
}

/* WL colour refinement invariant of the magma with table P (m elements). */
uint64_t wl_invariant(const uint8_t *P, int m, uint64_t *colour_out) {
    uint64_t c[256], nc[256];
    for (int x = 0; x < m; x++) {
        uint64_t s = 0;
        for (int y = 0; y < m; y++) {
            int xy = P[x*m+y], yx = P[y*m+x];
            uint64_t fl = (xy==x) | (xy==y)<<1 | (yx==x)<<2 | (yx==y)<<3 | (xy==yx)<<4 | (x==y)<<5;
            s += mix64(fl ^ 0x5151);
        }
        int xx = P[x*m+x];
        c[x] = mix64(s ^ mix64((uint64_t)(xx==x) | (uint64_t)(P[xx*m+x]==xx)<<1));
    }
    int d = ndistinct(c, m), rounds = 0;
    for (;;) {
        for (int x = 0; x < m; x++) {
            uint64_t s = 0;
            for (int y = 0; y < m; y++) {
                int xy = P[x*m+y], yx = P[y*m+x];
                uint64_t fl = (xy==x) | (xy==y)<<1 | (yx==x)<<2 | (yx==y)<<3 | (xy==yx)<<4 | (x==y)<<5;
                uint64_t h = mix64(c[y] ^ 0x1234);
                h = mix64(h ^ c[xy]);
                h = mix64(h + 0x77 * c[yx]);
                s += mix64(h ^ fl);
            }
            nc[x] = mix64(c[x] * 31 + s);
        }
        int nd = ndistinct(nc, m); rounds++;
        memcpy(c, nc, sizeof(uint64_t)*m);
        if (nd == d) break;
        d = nd;
    }
    if (colour_out) memcpy(colour_out, c, sizeof(uint64_t)*m);
    uint64_t inv = mix64(rounds * 1000003ULL + d);
    uint64_t s = 0; for (int x = 0; x < m; x++) s += mix64(c[x] ^ 0xabcdef);
    return mix64(inv ^ s);
}

static int nthreads = 3;
static void *worker(void *arg) {
    long tid = (long)arg;
    uint8_t *P = malloc(256*256);
    for (int r = tid; r < NR; r += nthreads) {
        build_P(T + (size_t)R[r].k*n*n, R[r].op, P);
        R[r].inv = wl_invariant(P, M, NULL);
    }
    free(P); return NULL;
}
static int cmp(const void *a, const void *b) {
    const rec_t *x = a, *y = b;
    if (x->inv != y->inv) return x->inv < y->inv ? -1 : 1;
    if (x->k != y->k) return x->k < y->k ? -1 : 1;
    return (int)x->op - (int)y->op;
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage\n"); return 1; }
    n = atoi(argv[2]); M = (1 << n) - 1;
    if (argc > 4) nthreads = atoi(argv[4]);
    FILE *f = fopen(argv[1], "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f);
    N = sz / (n*n); T = malloc(sz); if (fread(T, 1, sz, f) != (size_t)sz) return 1; fclose(f);
    selfdual = calloc(N, 1);
    int nsd = 0;
    for (int k = 0; k < N; k++) {
        const uint8_t *t = T + (size_t)k*n*n;
        for (int i = 0; i < n*n; i++) if (t[i] >= n) { fprintf(stderr, "bad entry %d\n", k); return 2; }
        if (!assoc(t)) { fprintf(stderr, "non-associative table %d\n", k); return 2; }
        selfdual[k] = is_selfdual(t); nsd += selfdual[k];
    }
    NR = 0; R = malloc(sizeof(rec_t) * 2 * N);
    for (int k = 0; k < N; k++) {
        R[NR++] = (rec_t){0, k, 0};
        if (!selfdual[k]) R[NR++] = (rec_t){0, k, 1};
    }
    printf("n=%d library=%d selfdual=%d objects(up to iso)=%d\n", n, N, nsd, NR); fflush(stdout);
    pthread_t th[16];
    for (long i = 0; i < nthreads; i++) pthread_create(&th[i], NULL, worker, (void*)i);
    for (int i = 0; i < nthreads; i++) pthread_join(th[i], NULL);
    qsort(R, NR, sizeof(rec_t), cmp);
    char fn[512];
    snprintf(fn, sizeof fn, "%s_inv.bin", argv[3]);
    FILE *o = fopen(fn, "wb"); fwrite(R, sizeof(rec_t), NR, o); fclose(o);
    snprintf(fn, sizeof fn, "%s_collisions.txt", argv[3]);
    o = fopen(fn, "w");
    int groups = 0, inGroups = 0, distinct = 0;
    for (int i = 0; i < NR; ) {
        int j = i; while (j < NR && R[j].inv == R[i].inv) j++;
        distinct++;
        if (j - i > 1) {
            groups++; inGroups += j - i;
            fprintf(o, "%016llx %d", (unsigned long long)R[i].inv, j - i);
            for (int q = i; q < j; q++) fprintf(o, " %u:%u", R[q].k, R[q].op);
            fprintf(o, "\n");
        }
        i = j;
    }
    fclose(o);
    printf("distinct invariants=%d collision_groups=%d objects_in_groups=%d\n", distinct, groups, inGroups);
    snprintf(fn, sizeof fn, "%s_selfdual.bin", argv[3]);
    o = fopen(fn, "wb"); fwrite(selfdual, 1, N, o); fclose(o);
    return 0;
}
