/* ts_stage2.c -- stronger invariant for collision groups of ts_main.
 *
 * Invariant I2(P) = (stable WL colouring c of P;  choose the target cell C =
 * the non-singleton colour class of minimum size, ties broken by minimum colour
 * value -- an isomorphism-invariant choice;  for every x in C individualise x,
 * refine to a stable colouring, hash it;  I2 = hash of the multiset of these
 * hashes together with the original WL invariant).  If the stable colouring is
 * discrete, I2 = hash of the WL invariant (already complete up to hash).
 * All steps commute with relabelling, so I2 is an isomorphism invariant of P.
 *
 * Input: collisions file of ts_main.  Output: the sub-groups that still collide
 * (same format), to stdout.  Usage: ts_stage2 <tables.bin> <n> <collisions> [threads]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>

static int n, M;
static uint8_t *T;

static inline uint64_t mix64(uint64_t z) {
    z += 0x9e3779b97f4a7c15ULL;
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}
static void build_P(const uint8_t *t, int op, uint8_t *P) {
    for (int A = 1; A <= M; A++) for (int B = 1; B <= M; B++) {
        int r = 0;
        for (int a = 0; a < n; a++) if (A >> a & 1)
            for (int b = 0; b < n; b++) if (B >> b & 1)
                r |= 1 << (op ? t[b*n+a] : t[a*n+b]);
        P[(A-1)*M + (B-1)] = r - 1;
    }
}
static int cmpu64(const void *a, const void *b) { uint64_t x = *(uint64_t*)a, y = *(uint64_t*)b; return x < y ? -1 : x > y; }
static int ndistinct(const uint64_t *c, int m) {
    uint64_t tmp[256]; memcpy(tmp, c, m*sizeof(uint64_t)); qsort(tmp, m, 8, cmpu64);
    int d = 1; for (int i = 1; i < m; i++) if (tmp[i] != tmp[i-1]) d++; return d;
}
/* refine colouring c in place until the number of classes is stable */
static void refine(const uint8_t *P, int m, uint64_t *c) {
    uint64_t nc[256]; int d = ndistinct(c, m);
    for (;;) {
        for (int x = 0; x < m; x++) {
            uint64_t s = 0;
            for (int y = 0; y < m; y++) {
                int xy = P[x*m+y], yx = P[y*m+x];
                uint64_t fl = (xy==x) | (xy==y)<<1 | (yx==x)<<2 | (yx==y)<<3 | (xy==yx)<<4 | (x==y)<<5;
                uint64_t h = mix64(c[y] ^ 0x1234); h = mix64(h ^ c[xy]); h = mix64(h + 0x77 * c[yx]);
                s += mix64(h ^ fl);
            }
            nc[x] = mix64(c[x] * 31 + s);
        }
        int nd = ndistinct(nc, m); memcpy(c, nc, 8*m);
        if (nd == d) return; d = nd;
    }
}
static uint64_t colhash(const uint64_t *c, int m) {
    uint64_t s = 0; for (int x = 0; x < m; x++) s += mix64(c[x] ^ 0xabcdef); return mix64(s ^ ndistinct(c, m));
}
static uint64_t inv2(const uint8_t *P, int m) {
    uint64_t c[256], c2[256];
    for (int x = 0; x < m; x++) {
        int xx = P[x*m+x];
        c[x] = mix64((uint64_t)(xx==x) | (uint64_t)(P[xx*m+x]==xx)<<1);
    }
    refine(P, m, c);
    uint64_t base = colhash(c, m);
    /* find target cell */
    uint64_t best = 0; int bestsz = 1 << 30;
    for (int x = 0; x < m; x++) {
        int sz = 0; for (int y = 0; y < m; y++) sz += c[y] == c[x];
        if (sz > 1 && (sz < bestsz || (sz == bestsz && c[x] < best))) { bestsz = sz; best = c[x]; }
    }
    if (bestsz == 1 << 30) return mix64(base);
    uint64_t acc = 0;
    for (int x = 0; x < m; x++) if (c[x] == best) {
        memcpy(c2, c, 8*m); c2[x] = mix64(c2[x] ^ 0xdeadbeefULL);
        refine(P, m, c2);
        acc += mix64(colhash(c2, m) ^ 0x5555);
    }
    return mix64(base ^ mix64(acc + bestsz));
}

typedef struct { int g; int *k, *op; uint64_t *h; } grp_t;
static grp_t *G; static int NG; static int nthreads = 3;
static void *worker(void *arg) {
    long tid = (long)arg; uint8_t *P = malloc(256*256);
    for (int i = tid; i < NG; i += nthreads)
        for (int j = 0; j < G[i].g; j++) { build_P(T + (size_t)G[i].k[j]*n*n, G[i].op[j], P); G[i].h[j] = inv2(P, M); }
    free(P); return NULL;
}
int main(int argc, char **argv) {
    n = atoi(argv[2]); M = (1 << n) - 1; if (argc > 4) nthreads = atoi(argv[4]);
    FILE *f = fopen(argv[1], "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f);
    T = malloc(sz); if (fread(T, 1, sz, f) != (size_t)sz) return 1; fclose(f);
    FILE *c = fopen(argv[3], "r"); static char line[1 << 20]; int cap = 1024; G = malloc(cap*sizeof(grp_t)); NG = 0;
    while (fgets(line, sizeof line, c)) {
        char *tok = strtok(line, " \n"); tok = strtok(NULL, " \n"); int g = atoi(tok);
        if (NG == cap) { cap *= 2; G = realloc(G, cap*sizeof(grp_t)); }
        G[NG].g = g; G[NG].k = malloc(g*4); G[NG].op = malloc(g*4); G[NG].h = malloc(g*8);
        for (int i = 0; i < g; i++) { tok = strtok(NULL, " \n"); sscanf(tok, "%d:%d", &G[NG].k[i], &G[NG].op[i]); }
        NG++;
    }
    pthread_t th[16];
    for (long i = 0; i < nthreads; i++) pthread_create(&th[i], NULL, worker, (void*)i);
    for (int i = 0; i < nthreads; i++) pthread_join(th[i], NULL);
    long outg = 0, outm = 0;
    for (int i = 0; i < NG; i++) {
        int g = G[i].g; char *done = calloc(g, 1);
        for (int a = 0; a < g; a++) if (!done[a]) {
            int cnt = 0; for (int b = a; b < g; b++) if (!done[b] && G[i].h[b] == G[i].h[a]) cnt++;
            if (cnt > 1) {
                printf("%016llx %d", (unsigned long long)G[i].h[a], cnt);
                for (int b = a; b < g; b++) if (!done[b] && G[i].h[b] == G[i].h[a]) { printf(" %d:%d", G[i].k[b], G[i].op[b]); done[b] = 1; }
                printf("\n"); outg++; outm += cnt;
            }
            done[a] = 1;
        }
        free(done);
    }
    fprintf(stderr, "input_groups=%d remaining_groups=%ld remaining_members=%ld\n", NG, outg, outm);
    return 0;
}
