/* ts_check.c -- INDEPENDENT checker for the Tamura-Shafer computation at order n.
 *
 * Written separately from ts_main / ts_stage2 / ts_exact; shares no code and no
 * libraries (no nauty).  It re-derives everything from the raw tables:
 *   1. associativity of every table;
 *   2. self-duality by brute force over all n! relabellings (Heap's algorithm);
 *      checks the resulting number of semigroups up to isomorphism against the
 *      known value (argument 4, OEIS A027851);
 *   3. P(S) built from the definition (AB = {ab}) ;
 *   4. invariant J(P): exact per-element profile (idempotency, index, period,
 *      sizes of XP, PX, PXP, numbers of left/right fixers, square roots,
 *      factorisations, commuting elements), followed by 3 rounds of profile
 *      refinement; J = 128-bit hash of the sorted multiset of final profiles;
 *   5. pairs with equal J are decided by an exact backtracking isomorphism search
 *      (individualisation + refinement, with free-twin pruning); a found
 *      isomorphism is verified entry by entry.
 * Exit status 3 and "ISOMORPHIC" lines if any P(S) ~= P(T) with S, T distinct.
 * Usage: ts_check <tables.bin> <n> <out_prefix> <expected_count> [threads]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>

static int n, N, M, nth = 3;
static uint8_t *T;

/* ---------- hashing (different constants / construction from ts_main) ---------- */
typedef struct { uint64_t a, b; } h128;
static inline uint64_t fmix(uint64_t k) { /* murmur3 finaliser */
    k ^= k >> 33; k *= 0xff51afd7ed558ccdULL; k ^= k >> 33; k *= 0xc4ceb9fe1a85ec53ULL; k ^= k >> 33; return k;
}
static inline uint64_t hv(const uint64_t *v, int len, uint64_t seed) {
    uint64_t h = seed ^ (uint64_t)len * 0x87c37b91114253d5ULL;
    for (int i = 0; i < len; i++) h = fmix(h ^ fmix(v[i] + 0x4cf5ad432745937fULL * (i + 1)));
    return h;
}

/* ---------- semigroup basics ---------- */
static int assoc(const uint8_t *t) {
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) for (int z = 0; z < n; z++)
        if (t[t[x*n+y]*n+z] != t[x*n+t[y*n+z]]) return 0;
    return 1;
}
/* is there a permutation p with p(t[x][y]) = t[p(y)][p(x)] ? (Heap's algorithm over all n!) */
static int selfdual_bf(const uint8_t *t) {
    int p[8], c[8];
    for (int i = 0; i < n; i++) { p[i] = i; c[i] = 0; }
    for (;;) {
        int ok = 1;
        for (int x = 0; x < n && ok; x++) for (int y = 0; y < n; y++)
            if (p[t[x*n+y]] != t[p[y]*n+p[x]]) { ok = 0; break; }
        if (ok) return 1;
        int i = 0;
        while (i < n && c[i] >= i) { c[i] = 0; i++; }
        if (i >= n) return 0;
        int j = (i % 2 == 0) ? 0 : c[i];
        int tmp = p[j]; p[j] = p[i]; p[i] = tmp;
        c[i]++;
    }
}

/* P(S) on indices 0..M-1 (index = mask-1) straight from the definition */
static void powtab(const uint8_t *t, int op, uint8_t *P) {
    for (int A = 1; A <= M; A++) for (int B = 1; B <= M; B++) {
        unsigned r = 0;
        for (int a = 0; a < n; a++) if (A & (1 << a))
            for (int b = 0; b < n; b++) if (B & (1 << b))
                r |= 1u << (op ? t[b*n+a] : t[a*n+b]);
        P[(A-1)*M + (B-1)] = (uint8_t)(r - 1);
    }
}

/* ---------- invariant J ---------- */
static int cmp64(const void *a, const void *b) { uint64_t x = *(const uint64_t*)a, y = *(const uint64_t*)b; return (x > y) - (x < y); }

static void profiles(const uint8_t *P, int m, uint64_t *prof) {
    static __thread int cnt[256]; static __thread uint8_t seen[256];
    memset(cnt, 0, sizeof cnt);
    for (int i = 0; i < m*m; i++) cnt[P[i]]++;                       /* factorisations */
    for (int x = 0; x < m; x++) {
        uint64_t f[16]; int k = 0;
        /* index and period */
        int pw[300]; int cur = x, len = 0; int idx = -1, per = -1;
        static __thread int posof[256];
        for (int i = 0; i < m; i++) posof[i] = -1;
        while (posof[cur] < 0) { posof[cur] = len; pw[len++] = cur; cur = P[cur*m + x]; }
        idx = posof[cur]; per = len - posof[cur];
        f[k++] = (P[x*m+x] == x); f[k++] = idx; f[k++] = per;
        memset(seen, 0, m); int r = 0; for (int y = 0; y < m; y++) if (!seen[P[x*m+y]]) { seen[P[x*m+y]] = 1; r++; }
        f[k++] = r;
        memset(seen, 0, m); int l = 0; for (int y = 0; y < m; y++) if (!seen[P[y*m+x]]) { seen[P[y*m+x]] = 1; l++; }
        f[k++] = l;
        int a1 = 0, a2 = 0, a3 = 0, a4 = 0, sq = 0, cm = 0;
        for (int y = 0; y < m; y++) {
            a1 += P[x*m+y] == y; a2 += P[y*m+x] == y; a3 += P[x*m+y] == x; a4 += P[y*m+x] == x;
            sq += P[y*m+y] == x; cm += P[x*m+y] == P[y*m+x];
        }
        f[k++] = a1; f[k++] = a2; f[k++] = a3; f[k++] = a4; f[k++] = sq; f[k++] = cm; f[k++] = cnt[x];
        /* |XPX| */
        memset(seen, 0, m); int two = 0;
        for (int y = 0; y < m; y++) { int v = P[P[x*m+y]*m + x]; if (!seen[v]) { seen[v] = 1; two++; } }
        f[k++] = two;
        prof[x] = hv(f, k, 0x1111);
    }
}
static void refine_round(const uint8_t *P, int m, const uint64_t *c, uint64_t *nc) {
    uint64_t trip[256];
    for (int x = 0; x < m; x++) {
        for (int y = 0; y < m; y++) {
            uint64_t v[3] = { c[y], c[P[x*m+y]], c[P[y*m+x]] };
            trip[y] = hv(v, 3, 0x2222);
        }
        qsort(trip, m, 8, cmp64);
        uint64_t h = hv(trip, m, c[x]);
        nc[x] = h;
    }
}
static h128 J(const uint8_t *P, int m) {
    uint64_t c[256], nc[256];
    profiles(P, m, c);
    for (int r = 0; r < 3; r++) { refine_round(P, m, c, nc); memcpy(c, nc, 8*m); }
    qsort(c, m, 8, cmp64);
    h128 h = { hv(c, m, 0xA5A5), hv(c, m, 0x5A5A1234) };
    return h;
}

/* ---------- exact isomorphism search ---------- */
typedef struct { const uint8_t *P1, *P2; int m; int free1[256], free2[256]; int tw2[256]; long nodes; } iso_ctx;

static void refine_joint(iso_ctx *X, uint64_t *c1, uint64_t *c2) {
    /* refine both colourings with the same function until the number of classes of c1 is stable */
    uint64_t n1[256], n2[256], s[256];
    int m = X->m;
    for (int it = 0; it < m; it++) {
        refine_round(X->P1, m, c1, n1); refine_round(X->P2, m, c2, n2);
        memcpy(s, n1, 8*m); qsort(s, m, 8, cmp64);
        int d0 = 1; for (int i = 1; i < m; i++) d0 += s[i] != s[i-1];
        memcpy(s, c1, 8*m); qsort(s, m, 8, cmp64);
        int d1 = 1; for (int i = 1; i < m; i++) d1 += s[i] != s[i-1];
        memcpy(c1, n1, 8*m); memcpy(c2, n2, 8*m);
        if (d0 == d1) break;
    }
}
static int same_multiset(const uint64_t *a, const uint64_t *b, int m) {
    uint64_t x[256], y[256]; memcpy(x, a, 8*m); memcpy(y, b, 8*m); qsort(x, m, 8, cmp64); qsort(y, m, 8, cmp64);
    return memcmp(x, y, 8*m) == 0;
}
static int verify_iso(iso_ctx *X, const int *phi) {
    int m = X->m; char used[256] = {0};
    for (int i = 0; i < m; i++) { if (used[phi[i]]) return 0; used[phi[i]] = 1; }
    for (int a = 0; a < m; a++) for (int b = 0; b < m; b++)
        if (phi[X->P1[a*m+b]] != X->P2[phi[a]*m + phi[b]]) return 0;
    return 1;
}
static int search(iso_ctx *X, uint64_t *c1, uint64_t *c2, char *ind2, int *phi_out) {
    int m = X->m; X->nodes++;
    if (X->nodes > 200000000L) { fprintf(stderr, "node limit\n"); exit(4); }
    refine_joint(X, c1, c2);
    if (!same_multiset(c1, c2, m)) return 0;
    /* target cell: smallest non-singleton class of c1, ties -> smallest colour */
    uint64_t best = 0; int bs = 1 << 30;
    for (int x = 0; x < m; x++) { int s = 0; for (int y = 0; y < m; y++) s += c1[y] == c1[x];
        if (s > 1 && (s < bs || (s == bs && c1[x] < best))) { bs = s; best = c1[x]; } }
    if (bs == 1 << 30) { /* discrete */
        int phi[256];
        for (int x = 0; x < m; x++) { phi[x] = -1; for (int y = 0; y < m; y++) if (c2[y] == c1[x]) phi[x] = y; }
        if (verify_iso(X, phi)) { memcpy(phi_out, phi, sizeof(int)*m); return 1; }
        return 0;
    }
    int x0 = -1; for (int x = 0; x < m; x++) if (c1[x] == best) { x0 = x; break; }
    uint64_t newc = fmix(best ^ 0x0BADF00DULL ^ (uint64_t)X->nodes * 0);
    newc = fmix(newc + 0x77);
    uint64_t d1[256], d2[256];
    char tried_tw[256]; memset(tried_tw, 0, m);
    for (int y = 0; y < m; y++) if (c2[y] == best) {
        /* free-twin pruning.  If y, y' are free twins of P2 (equal rows and columns,
         * neither a value of the table) then the transposition (y y') is an
         * automorphism of P2.  If neither y nor y' has been individualised on the
         * current branch, it fixes the branch, hence preserves the colouring c2, so the
         * subtree for y' is the image of the subtree for y: skip y'. */
        int prunable = X->free2[y] && !ind2[y];
        if (prunable && tried_tw[X->tw2[y]]) continue;
        if (prunable) tried_tw[X->tw2[y]] = 1;
        memcpy(d1, c1, 8*m); memcpy(d2, c2, 8*m);
        d1[x0] = fmix(d1[x0] ^ newc); d2[y] = fmix(d2[y] ^ newc);
        ind2[y] = 1;
        int found = search(X, d1, d2, ind2, phi_out);
        ind2[y] = 0;
        if (found) return 1;
    }
    return 0;
}
/* free twins in P: same row, same column, never a value of the table */
static void twins(const uint8_t *P, int m, int *isfree, int *rep) {
    char isval[256] = {0};
    for (int i = 0; i < m*m; i++) isval[P[i]] = 1;
    for (int x = 0; x < m; x++) { isfree[x] = !isval[x]; rep[x] = x; }
    for (int x = 0; x < m; x++) if (isfree[x] && rep[x] == x)
        for (int y = x+1; y < m; y++) if (isfree[y] && rep[y] == y) {
            int ok = 1;
            for (int z = 0; z < m && ok; z++) if (P[x*m+z] != P[y*m+z] || P[z*m+x] != P[z*m+y]) ok = 0;
            if (ok) rep[y] = x;
        }
}
/* returns 1 iso (phi filled), 0 non-iso */
static int iso_test(const uint8_t *P1, const uint8_t *P2, int m, int *phi, long *nodes) {
    iso_ctx X; X.P1 = P1; X.P2 = P2; X.m = m; X.nodes = 0;
    int dummy[256], rep1[256];
    twins(P1, m, X.free1, rep1); twins(P2, m, X.free2, X.tw2);
    (void)dummy;
    uint64_t c1[256], c2[256]; char ind2[256] = {0};
    profiles(P1, m, c1); profiles(P2, m, c2);
    int r = search(&X, c1, c2, ind2, phi);
    *nodes = X.nodes;
    return r;
}

/* ---------- driver ---------- */
typedef struct { h128 h; uint32_t k, op; } obj_t;
static obj_t *O; static int NO;
static char *sd;
static void *w_sd(void *a) { long t = (long)a; for (int k = t; k < N; k += nth) sd[k] = selfdual_bf(T + (size_t)k*n*n); return NULL; }
static void *w_inv(void *a) {
    long t = (long)a; uint8_t *P = malloc(65536);
    for (int i = t; i < NO; i += nth) { powtab(T + (size_t)O[i].k*n*n, O[i].op, P); O[i].h = J(P, M); }
    free(P); return NULL;
}
static int cmpo(const void *a, const void *b) {
    const obj_t *x = a, *y = b;
    if (x->h.a != y->h.a) return x->h.a < y->h.a ? -1 : 1;
    if (x->h.b != y->h.b) return x->h.b < y->h.b ? -1 : 1;
    if (x->k != y->k) return x->k < y->k ? -1 : 1;
    return (int)x->op - (int)y->op;
}
typedef struct { int i, j; } pair_t;
static pair_t *PR; static int NPR; static int isoFound = 0; static long totalNodes = 0, maxNodes = 0;
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static void *w_pairs(void *a) {
    long t = (long)a; uint8_t *P1 = malloc(65536), *P2 = malloc(65536); int phi[256];
    for (int q = t; q < NPR; q += nth) {
        obj_t *x = &O[PR[q].i], *y = &O[PR[q].j];
        powtab(T + (size_t)x->k*n*n, x->op, P1); powtab(T + (size_t)y->k*n*n, y->op, P2);
        long nodes; int r = iso_test(P1, P2, M, phi, &nodes);
        pthread_mutex_lock(&mu);
        totalNodes += nodes; if (nodes > maxNodes) maxNodes = nodes;
        if (r) { isoFound++; printf("ISOMORPHIC P: %u:%u %u:%u\n", x->k, x->op, y->k, y->op); fflush(stdout); }
        pthread_mutex_unlock(&mu);
    }
    free(P1); free(P2); return NULL;
}
int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage\n"); return 1; }
    n = atoi(argv[2]); M = (1 << n) - 1; long expected = atol(argv[4]); if (argc > 5) nth = atoi(argv[5]);
    FILE *f = fopen(argv[1], "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f);
    N = sz / (n*n); T = malloc(sz); if (fread(T, 1, sz, f) != (size_t)sz) return 1; fclose(f);
    if (expected == 0) { /* control mode: argv[3] = file of "k:op k:op" pairs; exact test only */
        FILE *pf = fopen(argv[3], "r"); unsigned k1, o1, k2, o2; uint8_t *P1 = malloc(65536), *P2 = malloc(65536); int phi[256];
        int niso = 0, tot = 0;
        while (fscanf(pf, "%u:%u %u:%u", &k1, &o1, &k2, &o2) == 4) {
            powtab(T + (size_t)k1*n*n, o1, P1); powtab(T + (size_t)k2*n*n, o2, P2);
            h128 a = J(P1, M), b = J(P2, M);
            long nodes; int r = iso_test(P1, P2, M, phi, &nodes);
            printf("%u:%u %u:%u J_equal=%d iso=%d nodes=%ld\n", k1, o1, k2, o2, a.a == b.a && a.b == b.b, r, nodes);
            niso += r; tot++;
        }
        printf("control: %d pairs, %d isomorphic\n", tot, niso);
        return 0;
    }
    for (int k = 0; k < N; k++) {
        for (int i = 0; i < n*n; i++) if (T[(size_t)k*n*n+i] >= n) { printf("bad entry\n"); return 2; }
        if (!assoc(T + (size_t)k*n*n)) { printf("non-associative %d\n", k); return 2; }
    }
    sd = calloc(N, 1); pthread_t th[16];
    for (long i = 0; i < nth; i++) pthread_create(&th[i], NULL, w_sd, (void*)i);
    for (int i = 0; i < nth; i++) pthread_join(th[i], NULL);
    O = malloc(sizeof(obj_t) * 2 * N); NO = 0; int nsd = 0;
    for (int k = 0; k < N; k++) { O[NO++] = (obj_t){{0,0}, k, 0}; if (!sd[k]) O[NO++] = (obj_t){{0,0}, k, 1}; else nsd++; }
    printf("n=%d library=%d selfdual=%d semigroups_up_to_iso=%d expected=%ld %s\n", n, N, nsd, NO, expected, NO == expected ? "OK" : "MISMATCH");
    fflush(stdout);
    if (NO != expected) return 2;
    for (long i = 0; i < nth; i++) pthread_create(&th[i], NULL, w_inv, (void*)i);
    for (int i = 0; i < nth; i++) pthread_join(th[i], NULL);
    qsort(O, NO, sizeof(obj_t), cmpo);
    int cap = 1024; PR = malloc(cap*sizeof(pair_t)); NPR = 0; int distinct = 0, groups = 0;
    for (int i = 0; i < NO; ) {
        int j = i; while (j < NO && O[j].h.a == O[i].h.a && O[j].h.b == O[i].h.b) j++;
        distinct++; if (j - i > 1) groups++;
        for (int a = i; a < j; a++) for (int b = a+1; b < j; b++) {
            if (NPR == cap) { cap *= 2; PR = realloc(PR, cap*sizeof(pair_t)); }
            PR[NPR++] = (pair_t){a, b};
        }
        i = j;
    }
    printf("distinct J=%d groups=%d pairs_for_exact_test=%d\n", distinct, groups, NPR); fflush(stdout);
    char fn[512]; snprintf(fn, sizeof fn, "%s_pairs.txt", argv[3]);
    FILE *o = fopen(fn, "w");
    for (int q = 0; q < NPR; q++) fprintf(o, "%u:%u %u:%u\n", O[PR[q].i].k, O[PR[q].i].op, O[PR[q].j].k, O[PR[q].j].op);
    fclose(o);
    for (long i = 0; i < nth; i++) pthread_create(&th[i], NULL, w_pairs, (void*)i);
    for (int i = 0; i < nth; i++) pthread_join(th[i], NULL);
    printf("exact tests done: pairs=%d isomorphic=%d total_nodes=%ld max_nodes=%ld\n", NPR, isoFound, totalNodes, maxNodes);
    printf("RESULT n=%d: %s\n", n, isoFound ? "ISOMORPHIC PAIR FOUND" : "all P(S) pairwise non-isomorphic");
    return isoFound ? 3 : 0;
}
