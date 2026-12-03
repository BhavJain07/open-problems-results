/* au_power.c -- AUDIT: independent power-semigroup isomorphism checker.
 * Shares no code with scripts/.  Exact (hash-free) canonical colour refinement:
 * colours are ranks of exact signatures, computed jointly over all magmas being
 * compared, so colours are comparable across magmas without hashing.  Hashing is
 * used only to bucket whole objects (a hash collision can only merge buckets).
 *
 * Modes
 *   full    <tables> <sd> <n> <out> <thr>          : all objects of R_n; invariant; exact test of every pair in every bucket
 *   pairs   <tables> <sd> <n> <pairsfile> <thr>     : decide listed pairs "k:op k:op"
 *   groups  <tables> <sd> <n> <groupsfile> <thr> [sample_every] : decide all pairs inside listed groups ("inv g k:op ...")
 *   control <tables> <sd> <n> <count> <seed>        : positive controls: P vs random relabelling of P, and P(S) vs P(sigma S)
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>

#define MAXM 127
static int n, M, NT, nth = 3;
static uint8_t *TB, *SD;

/* ---------- build P(S): index = mask-1; AB computed as union over a in A of aB ---------- */
static void buildP(const uint8_t *t, int op, uint8_t *P) {
    uint8_t aB[8][128];
    for (int a = 0; a < n; a++) for (int B = 1; B <= M; B++) {
        unsigned r = 0;
        for (int b = 0; b < n; b++) if (B >> b & 1) r |= 1u << (op ? t[b*n+a] : t[a*n+b]);
        aB[a][B] = (uint8_t)r;
    }
    for (int A = 1; A <= M; A++) for (int B = 1; B <= M; B++) {
        unsigned r = 0;
        for (int a = 0; a < n; a++) if (A >> a & 1) r |= aB[a][B];
        P[(A-1)*M + (B-1)] = (uint8_t)(r - 1);
    }
}

/* ---------- hashing (bucketing only) ---------- */
typedef struct { uint64_t a, b; } H;
static inline uint64_t sm(uint64_t z) { z += 0x9E3779B97F4A7C15ull; z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull; z = (z ^ (z >> 27)) * 0x94D049BB133111EBull; return z ^ (z >> 31); }
static inline void hadd(H *h, uint64_t v) { h->a = sm(h->a ^ v) + 0x632BE59BD9B4E019ull; h->b = (h->b ^ sm(v + 0x7F4A7C15ull)) * 0x100000001B3ull + 0xA0761D6478BD642Full; }

/* ---------- exact features ---------- */
#define NF 15
static void features(const uint8_t *P, int m, const int *mult, uint32_t (*f)[NF]) {
    int fac[MAXM]; memset(fac, 0, sizeof fac);
    for (int i = 0; i < m*m; i++) fac[P[i]]++;
    for (int x = 0; x < m; x++) {
        uint8_t s1[MAXM] = {0}, s2[MAXM] = {0}, s3[MAXM] = {0};
        int r = 0, l = 0, xpx = 0, both = 0, comm = 0, sq = 0, lid = 0, rid = 0, lf = 0, rf = 0;
        for (int y = 0; y < m; y++) {
            int xy = P[x*m+y], yx = P[y*m+x];
            if (!s1[xy]) { s1[xy] = 1; r++; }
            if (!s2[yx]) { s2[yx] = 1; l++; }
            int z = P[xy*m+x]; if (!s3[z]) { s3[z] = 1; xpx++; }
            comm += xy == yx; sq += P[y*m+y] == x; lid += xy == y; rid += yx == y; lf += xy == x; rf += yx == x;
        }
        for (int z = 0; z < m; z++) both += s1[z] && s2[z];
        /* index / period of x: powers x^1, x^2, ... */
        int pos[MAXM]; for (int i = 0; i < m; i++) pos[i] = -1;
        int cur = x, k = 1; while (pos[cur] < 0) { pos[cur] = k++; cur = P[x*m+cur]; }
        int index = pos[cur], period = k - pos[cur];
        uint32_t v[NF] = { P[x*m+x] == x, index, period, r, l, xpx, both, comm, sq, lid, rid, lf, rf, fac[x], mult ? (uint32_t)mult[x] : 1u };
        memcpy(f[x], v, sizeof v);
    }
}

/* ---------- joint exact refinement ----------
 * K magmas (K = 1 or 2) of size m; col[k][x] canonical colour (rank), comparable across k.
 * One round: signature(k,x) = (col[k][x], sorted multiset {(col[y], col[xy], col[yx])}).
 * New colour = rank of signature among all K*m signatures.  Repeat until the number of
 * colours is stable.  If cert != NULL, the exact sorted signature list is fed into the hash. */
typedef struct { int K, m; const uint8_t *P[2]; const int *mult[2]; int col[2][MAXM]; } Ctx;
static __thread uint32_t SIG[2*MAXM][MAXM + 1];
static int sigcmp(int i, int j, int len) {
    const uint32_t *a = SIG[i], *b = SIG[j];
    for (int t = 0; t < len; t++) if (a[t] != b[t]) return a[t] < b[t] ? -1 : 1;
    return 0;
}
static void msort(int *a, int *tmp, int lo, int hi, int len) {
    if (hi - lo < 2) return;
    int mid = (lo + hi) / 2; msort(a, tmp, lo, mid, len); msort(a, tmp, mid, hi, len);
    int i = lo, j = mid, k = lo;
    while (i < mid && j < hi) tmp[k++] = sigcmp(a[i], a[j], len) <= 0 ? a[i++] : a[j++];
    while (i < mid) tmp[k++] = a[i++]; while (j < hi) tmp[k++] = a[j++];
    memcpy(a + lo, tmp + lo, sizeof(int) * (hi - lo));
}
static void rsort(uint32_t *v, int len) { /* LSD radix, 4 x 8 bits */
    uint32_t tmp[MAXM]; uint32_t *src = v, *dst = tmp;
    for (int sh = 0; sh < 32; sh += 8) {
        int cnt[257] = {0};
        for (int i = 0; i < len; i++) cnt[((src[i] >> sh) & 255) + 1]++;
        for (int i = 0; i < 256; i++) cnt[i+1] += cnt[i];
        for (int i = 0; i < len; i++) dst[cnt[(src[i] >> sh) & 255]++] = src[i];
        uint32_t *t = src; src = dst; dst = t;
    }
}
static int ncolours(Ctx *C) {
    char seen[2*MAXM + 2] = {0}; int d = 0;
    for (int k = 0; k < C->K; k++) for (int x = 0; x < C->m; x++) if (!seen[C->col[k][x]]) { seen[C->col[k][x]] = 1; d++; }
    return d;
}
static void rank_assign(Ctx *C, int len, H *cert) {
    int K = C->K, m = C->m, tot = K*m; int idx[2*MAXM], tmp[2*MAXM];
    for (int i = 0; i < tot; i++) idx[i] = i;
    msort(idx, tmp, 0, tot, len);
    int r = -1;
    for (int i = 0; i < tot; i++) {
        if (i == 0 || sigcmp(idx[i], idx[i-1], len) != 0) {
            r++;
            if (cert) { hadd(cert, 0xC0FFEEull); for (int t = 0; t < len; t++) hadd(cert, SIG[idx[i]][t]); }
        } else if (cert) hadd(cert, 0x5EED);
        C->col[idx[i] / m][idx[i] % m] = r;
    }
    if (cert) hadd(cert, 0xEEEE0000ull + r);
}
static void init_colours(Ctx *C, H *cert) {
    uint32_t f[MAXM][NF];
    for (int k = 0; k < C->K; k++) {
        features(C->P[k], C->m, C->mult[k], f);
        for (int x = 0; x < C->m; x++) memcpy(SIG[k*C->m + x], f[x], sizeof f[x]);
    }
    rank_assign(C, NF, cert);
}
static void refine(Ctx *C, H *cert) {
    int m = C->m, d = ncolours(C);
    for (;;) {
        for (int k = 0; k < C->K; k++) {
            const uint8_t *P = C->P[k]; const int *c = C->col[k];
            for (int x = 0; x < m; x++) {
                uint32_t *s = SIG[k*m + x]; s[0] = c[x];
                for (int y = 0; y < m; y++) s[1+y] = (uint32_t)c[y] << 20 | (uint32_t)c[P[x*m+y]] << 10 | (uint32_t)c[P[y*m+x]];
                rsort(s + 1, m);
            }
        }
        rank_assign(C, m + 1, cert);
        int nd = ncolours(C);
        if (nd == d) break;
        d = nd;
    }
}
static H certificate(const uint8_t *P, int m) {
    Ctx C; C.K = 1; C.m = m; C.P[0] = P; C.mult[0] = NULL; H h = { 0x1234567ull, 0x89ABCDEFull };
    init_colours(&C, &h); refine(&C, &h);
    return h;
}

/* ---------- exact isomorphism search (individualisation-refinement, no pruning) ---------- */
typedef struct { long nodes, limit; int phi[MAXM]; } Srch;
static int verify(const uint8_t *P1, const uint8_t *P2, int m, const int *phi) {
    char used[MAXM] = {0};
    for (int x = 0; x < m; x++) { if (phi[x] < 0 || phi[x] >= m || used[phi[x]]) return 0; used[phi[x]] = 1; }
    for (int a = 0; a < m; a++) for (int b = 0; b < m; b++) if (phi[P1[a*m+b]] != P2[phi[a]*m + phi[b]]) return 0;
    return 1;
}
/* returns 1 iso, 0 not, -1 limit */
static int dfs(Ctx *C, Srch *S) {
    if (++S->nodes > S->limit) return -1;
    refine(C, NULL);
    int m = C->m, cnt1[2*MAXM+2] = {0}, cnt2[2*MAXM+2] = {0};
    for (int x = 0; x < m; x++) { cnt1[C->col[0][x]]++; cnt2[C->col[1][x]]++; }
    for (int c = 0; c < 2*MAXM+2; c++) if (cnt1[c] != cnt2[c]) return 0;
    int best = -1, bs = 1 << 30;
    for (int c = 0; c < 2*MAXM+2; c++) if (cnt1[c] > 1 && cnt1[c] < bs) { bs = cnt1[c]; best = c; }
    if (best < 0) {
        int inv2[2*MAXM+2]; for (int y = 0; y < m; y++) inv2[C->col[1][y]] = y;
        for (int x = 0; x < m; x++) S->phi[x] = inv2[C->col[0][x]];
        if (verify(C->P[0], C->P[1], m, S->phi)) return 1;
        return 0;
    }
    int x0 = -1; for (int x = 0; x < m; x++) if (C->col[0][x] == best) { x0 = x; break; }
    int newc = 2*MAXM + 1; /* unused rank value (ranks < 2*MAXM) */
    int saved[2][MAXM]; memcpy(saved, C->col, sizeof saved);
    int any_limit = 0;
    for (int y = 0; y < m; y++) if (saved[1][y] == best) {
        memcpy(C->col, saved, sizeof saved);
        C->col[0][x0] = newc; C->col[1][y] = newc;
        int r = dfs(C, S);
        if (r == 1) return 1;
        if (r < 0) any_limit = 1;
    }
    memcpy(C->col, saved, sizeof saved);
    return any_limit ? -1 : 0;
}
/* free-twin quotient: free = never a value of the table; free twins = free with equal
 * rows and columns.  Products are never free, so keeping one representative per free-twin
 * class gives a submagma; (reduced magma, class sizes) is a complete invariant-preserving
 * reduction: P1 ~= P2  iff  reduced magmas are isomorphic by a map preserving class sizes. */
static int reduce(const uint8_t *P, int m, uint8_t *R, int *mult) {
    char isval[MAXM] = {0}; for (int i = 0; i < m*m; i++) isval[P[i]] = 1;
    int rep[MAXM], newid[MAXM], mm = 0;
    for (int x = 0; x < m; x++) {
        rep[x] = x;
        if (!isval[x]) for (int y = 0; y < x; y++) if (!isval[y] && rep[y] == y) {
            int ok = 1; for (int z = 0; z < m && ok; z++) if (P[x*m+z] != P[y*m+z] || P[z*m+x] != P[z*m+y]) ok = 0;
            if (ok) { rep[x] = y; break; }
        }
    }
    for (int x = 0; x < m; x++) if (rep[x] == x) { newid[x] = mm; mult[mm] = 0; mm++; }
    for (int x = 0; x < m; x++) mult[newid[rep[x]]]++;
    for (int x = 0; x < m; x++) if (rep[x] == x) for (int y = 0; y < m; y++) if (rep[y] == y) {
        int v = P[x*m+y]; if (rep[v] != v) { fprintf(stderr, "reduce: value not a rep\n"); exit(9); }
        R[newid[x]*mm + newid[y]] = newid[v];
    }
    return mm;
}
static int iso_exact(const uint8_t *P1, const uint8_t *P2, int m, long limit, long *nodes, int *phi) {
    uint8_t R1[MAXM*MAXM], R2[MAXM*MAXM]; int u1[MAXM], u2[MAXM];
    int m1 = reduce(P1, m, R1, u1), m2 = reduce(P2, m, R2, u2);
    *nodes = 0;
    if (m1 != m2) return 0;
    Ctx C; C.K = 2; C.m = m1; C.P[0] = R1; C.P[1] = R2; C.mult[0] = u1; C.mult[1] = u2;
    init_colours(&C, NULL);
    Srch S; S.nodes = 0; S.limit = limit;
    int r = dfs(&C, &S);
    if (r == 1) for (int x = 0; x < m1; x++) if (u1[x] != u2[S.phi[x]]) { fprintf(stderr, "mult mismatch\n"); exit(9); }
    *nodes = S.nodes; (void)phi;
    return r;
}

/* ---------- object list / data ---------- */
typedef struct { H h; int k, op; } Obj;
static Obj *O; static int NO;
static void load(const char *tf, const char *sdf) {
    FILE *f = fopen(tf, "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f);
    TB = malloc(sz); if (fread(TB, 1, sz, f) != (size_t)sz) exit(1); fclose(f); NT = sz / (n*n);
    f = fopen(sdf, "rb"); SD = malloc(NT); if (fread(SD, 1, NT, f) != (size_t)NT) exit(1); fclose(f);
}
static void *w_cert(void *arg) {
    long id = (long)arg; uint8_t *P = malloc(MAXM*MAXM);
    for (int i = id; i < NO; i += nth) { buildP(TB + (size_t)O[i].k*n*n, O[i].op, P); O[i].h = certificate(P, M); }
    free(P); return NULL;
}
static int cmpobj(const void *a, const void *b) {
    const Obj *x = a, *y = b;
    if (x->h.a != y->h.a) return x->h.a < y->h.a ? -1 : 1;
    if (x->h.b != y->h.b) return x->h.b < y->h.b ? -1 : 1;
    if (x->k != y->k) return x->k < y->k ? -1 : 1;
    return x->op - y->op;
}
typedef struct { int k1, o1, k2, o2; } Pair;
static Pair *PRS; static long NPRS; static long nIso = 0, nLim = 0, totNodes = 0, maxNodes = 0;
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static void *w_pairs(void *arg) {
    long id = (long)arg; uint8_t *P1 = malloc(MAXM*MAXM), *P2 = malloc(MAXM*MAXM);
    for (long q = id; q < NPRS; q += nth) {
        Pair *p = &PRS[q];
        buildP(TB + (size_t)p->k1*n*n, p->o1, P1); buildP(TB + (size_t)p->k2*n*n, p->o2, P2);
        long nodes; int r = iso_exact(P1, P2, M, 2000000L, &nodes, NULL);
        pthread_mutex_lock(&mu);
        totNodes += nodes; if (nodes > maxNodes) maxNodes = nodes;
        if (r == 1) { nIso++; printf("ISOMORPHIC %d:%d %d:%d\n", p->k1, p->o1, p->k2, p->o2); fflush(stdout); }
        if (r < 0) { nLim++; printf("UNRESOLVED %d:%d %d:%d\n", p->k1, p->o1, p->k2, p->o2); fflush(stdout); }
        pthread_mutex_unlock(&mu);
    }
    free(P1); free(P2); return NULL;
}
static void run_pairs(void) {
    pthread_t th[8];
    for (long i = 0; i < nth; i++) pthread_create(&th[i], NULL, w_pairs, (void*)i);
    for (int i = 0; i < nth; i++) pthread_join(th[i], NULL);
    printf("pairs=%ld isomorphic=%ld unresolved=%ld total_nodes=%ld max_nodes=%ld\n", NPRS, nIso, nLim, totNodes, maxNodes);
}
static void addpair(long *cap, int k1, int o1, int k2, int o2) {
    if (NPRS == *cap) { *cap = *cap ? *cap * 2 : 1024; PRS = realloc(PRS, *cap * sizeof(Pair)); }
    PRS[NPRS++] = (Pair){k1, o1, k2, o2};
}
static uint64_t rng = 88172645463325252ull;
static uint64_t xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage\n"); return 1; }
    const char *mode = argv[1]; n = atoi(argv[4]); M = (1 << n) - 1;
    load(argv[2], argv[3]);
    if (!strcmp(mode, "full")) {
        if (argc > 6) nth = atoi(argv[6]);
        O = malloc(sizeof(Obj) * 2 * NT); NO = 0;
        for (int k = 0; k < NT; k++) { O[NO++] = (Obj){{0,0}, k, 0}; if (!SD[k]) O[NO++] = (Obj){{0,0}, k, 1}; }
        pthread_t th[8];
        for (long i = 0; i < nth; i++) pthread_create(&th[i], NULL, w_cert, (void*)i);
        for (int i = 0; i < nth; i++) pthread_join(th[i], NULL);
        qsort(O, NO, sizeof(Obj), cmpobj);
        long cap = 0, groups = 0, inG = 0, distinct = 0, maxg = 0;
        FILE *g = fopen(argv[5], "w");
        for (int i = 0; i < NO; ) {
            int j = i; while (j < NO && O[j].h.a == O[i].h.a && O[j].h.b == O[i].h.b) j++;
            distinct++;
            if (j - i > 1) {
                groups++; inG += j - i; if (j - i > maxg) maxg = j - i;
                fprintf(g, "%016llx %d", (unsigned long long)O[i].h.a, j - i);
                for (int a = i; a < j; a++) fprintf(g, " %d:%d", O[a].k, O[a].op);
                fprintf(g, "\n");
                for (int a = i; a < j; a++) for (int b = a+1; b < j; b++) addpair(&cap, O[a].k, O[a].op, O[b].k, O[b].op);
            }
            i = j;
        }
        fclose(g);
        printf("n=%d objects=%d distinct_certs=%ld groups=%ld objects_in_groups=%ld max_group=%ld pairs=%ld\n", n, NO, distinct, groups, inG, maxg, NPRS);
        fflush(stdout);
        run_pairs();
    } else if (!strcmp(mode, "pairs") || !strcmp(mode, "groups")) {
        if (argc > 6) nth = atoi(argv[6]);
        int every = argc > 7 ? atoi(argv[7]) : 1;
        FILE *f = fopen(argv[5], "r"); static char line[1 << 20]; long cap = 0, ln = 0, ng = 0;
        while (fgets(line, sizeof line, f)) {
            if (!strcmp(mode, "pairs")) { int a, b, c, d; if (sscanf(line, "%d:%d %d:%d", &a, &b, &c, &d) == 4) addpair(&cap, a, b, c, d); continue; }
            if (ln++ % every) continue;
            ng++;
            char *tok = strtok(line, " \n"); tok = strtok(NULL, " \n"); int gs = atoi(tok); int ks[1024], os[1024];
            for (int i = 0; i < gs; i++) { tok = strtok(NULL, " \n"); sscanf(tok, "%d:%d", &ks[i], &os[i]); }
            if (strtok(NULL, " \n")) { fprintf(stderr, "trailing tokens\n"); return 2; }
            for (int a = 0; a < gs; a++) for (int b = a+1; b < gs; b++) addpair(&cap, ks[a], os[a], ks[b], os[b]);
        }
        if (!strcmp(mode, "groups")) printf("groups_read=%ld\n", ng);
        run_pairs();
    } else if (!strcmp(mode, "control")) {
        int count = atoi(argv[5]); rng ^= argc > 6 ? (uint64_t)atoll(argv[6]) * 0x9E3779B97F4A7C15ull : 0;
        uint8_t *P = malloc(MAXM*MAXM), *Q = malloc(MAXM*MAXM), *R = malloc(MAXM*MAXM);
        int bad = 0, unres = 0; long mx = 0;
        for (int it = 0; it < count; it++) {
            int k = xr() % NT, op = SD[k] ? 0 : (int)(xr() & 1);
            buildP(TB + (size_t)k*n*n, op, P);
            /* (a) arbitrary relabelling pi of the M elements of P */
            int pi[MAXM]; for (int i = 0; i < M; i++) pi[i] = i;
            for (int i = M - 1; i > 0; i--) { int j = xr() % (i + 1); int t = pi[i]; pi[i] = pi[j]; pi[j] = t; }
            for (int a = 0; a < M; a++) for (int b = 0; b < M; b++) Q[pi[a]*M + pi[b]] = pi[P[a*M+b]];
            /* (b) relabelling sigma of S, then P(sigma S) */
            uint8_t t2[64]; const uint8_t *t = TB + (size_t)k*n*n; int sg[8];
            for (int i = 0; i < n; i++) sg[i] = i;
            for (int i = n - 1; i > 0; i--) { int j = xr() % (i + 1); int tt = sg[i]; sg[i] = sg[j]; sg[j] = tt; }
            for (int a = 0; a < n; a++) for (int b = 0; b < n; b++) t2[sg[a]*n + sg[b]] = sg[t[a*n+b]];
            buildP(t2, op, R);
            H h1 = certificate(P, M), h2 = certificate(Q, M), h3 = certificate(R, M);
            long nd1, nd2; int phi[MAXM];
            int r1 = iso_exact(P, Q, M, 20000L, &nd1, phi);
            int r2 = iso_exact(P, R, M, 20000L, &nd2, NULL);
            if (r1 < 0) unres++; if (r2 < 0) unres++;
            if (nd1 > mx) mx = nd1; if (nd2 > mx) mx = nd2;
            int ok = h1.a == h2.a && h1.b == h2.b && h1.a == h3.a && h1.b == h3.b && r1 != 0 && r2 != 0;
            if (!ok) { bad++; printf("CONTROL FAIL k=%d op=%d cert12=%d cert13=%d r1=%d r2=%d\n", k, op, h1.a==h2.a&&h1.b==h2.b, h1.a==h3.a&&h1.b==h3.b, r1, r2); }
        }
        printf("control n=%d count=%d failures(cert mismatch or search says NON-iso)=%d search_unresolved_at_20000_nodes=%d max_nodes=%ld\n", n, count, bad, unres, mx);
        return bad ? 3 : 0;
    }
    return 0;
}
