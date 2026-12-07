/*
 * netsearch.c -- exhaustive search for binary digital (t,m,s)-nets.
 *
 * Model.  A digital (t,m,s)-net over F2 with strength k = m-t is given by s
 * chains c_j^(0..k-1) of vectors in F2^m (row i of generator matrix C_j is
 * c_j^(i); rows >= k are irrelevant).  Net condition: for every composition
 * d_1+..+d_s = k the vectors {c_j^(i): i < d_j} are linearly independent.
 * Only the flags U_j^(l) = span(c_j^(0..l-1)) matter, so c_j^(l) is taken as a
 * canonical representative modulo U_j^(l).
 *
 * The last vector c_j^(k-1) occurs only in the composition d = k e_j, so it is
 * free (any vector outside U_j^(k-1)); it is not searched.
 *
 * Input (stdin): t m s, then a number N of level-0 configurations, each given as
 * s integers (the first vectors c_j^(0), bit i = coordinate i).  Level 0 is
 * supplied externally (classification of the embedded linear OA / kernel code).
 *
 * The search assigns levels 1..k-2 in level-major order (all chains at level 1,
 * then level 2, ...).  When c_j^(l) is assigned we require
 *     c_j^(l) not in U_j^(l) + W,
 * where W = all sums of elements of the already-assigned prefixes of the other
 * chains with total NRT weight <= k-(l+1).  Together with the induction
 * hypothesis this checks exactly every composition whose vectors are all
 * assigned, so a full assignment is a net and every net is reached.
 *
 * Forward checking: after each assignment, every not-yet-assigned chain at the
 * current level must still have a non-empty domain (domains only shrink).
 *
 * Output: for every level-0 configuration, number of search nodes and whether
 * a net was found (first solution printed, or all solutions counted with -a).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXS 64
#define MAXK 16
#define MAXM 20

static int t, m, s, k;
static uint32_t c[MAXS][MAXK];      /* chain vectors */
static int depth[MAXS];             /* number of assigned vectors per chain */
static uint32_t span[MAXS][1 << 10]; /* elements of U_j^(depth) (depth <= 10) */
static int pivot[MAXS][MAXK];       /* echelon basis pivots */
static uint32_t ech[MAXS][MAXK];    /* echelon basis */
static uint32_t *stamp;             /* forbidden marks, generation stamped */
static uint32_t gen = 0;
static long long nodes = 0, solutions = 0;
static int allmode = 0, quiet = 0;
static long long maxsol = 1;
static int curdim = 0;
static int maxlev = 1000; /* -L: only levels 1..maxlev (relaxation: parts <= maxlev+1) */  /* assigned vectors span exactly span(e_0..e_{curdim-1}) */

/* elements of chain i with NRT weight exactly e (e>=1): c_i^(e-1) + U_i^(e-1) */
static void mark_W(int skip, int ci, int budget, uint32_t acc, uint32_t *U, int usz) {
    /* recursion over chains ci..s-1, skip chain 'skip' */
    if (ci == s) {
        for (int u = 0; u < usz; u++) stamp[acc ^ U[u]] = gen;
        return;
    }
    mark_W(skip, ci + 1, budget, acc, U, usz);
    if (ci == skip) return;
    int dmax = depth[ci] < budget ? depth[ci] : budget;
    for (int e = 1; e <= dmax; e++) {
        uint32_t top = c[ci][e - 1];
        int n = 1 << (e - 1);
        for (int x = 0; x < n; x++)
            mark_W(skip, ci + 1, budget - e, acc ^ top ^ span[ci][x], U, usz);
    }
}

/* compute forbidden set for chain j at level l = depth[j]; returns gen */
static void forbid(int j) {
    int l = depth[j];
    gen++;
    if (gen == 0) { memset(stamp, 0, sizeof(uint32_t) << m); gen = 1; }
    mark_W(j, 0, k - (l + 1), 0, span[j], 1 << l);
}

static int is_rep(int j, uint32_t v) {
    for (int i = 0; i < depth[j]; i++) if ((v >> pivot[j][i]) & 1) return 0;
    return 1;
}

static void push(int j, uint32_t v) {
    int l = depth[j];
    c[j][l] = v;
    int n = 1 << l;
    for (int x = 0; x < n; x++) span[j][n + x] = span[j][x] ^ v;
    /* echelon: reduce v by existing basis then pick pivot = highest bit */
    uint32_t w = v;
    for (int i = 0; i < l; i++) if ((w >> pivot[j][i]) & 1) w ^= ech[j][i];
    int p = 31 - __builtin_clz(w);
    /* keep basis fully reduced on pivots */
    for (int i = 0; i < l; i++) if ((ech[j][i] >> p) & 1) ech[j][i] ^= w;
    ech[j][l] = w; pivot[j][l] = p;
    depth[j] = l + 1;
}

static void pop(int j) {
    int l = depth[j] - 1;
    depth[j] = l;
    /* rebuild echelon from scratch (cheap) */
    for (int i = 0; i < l; i++) {
        uint32_t w = c[j][i];
        for (int q = 0; q < i; q++) if ((w >> pivot[j][q]) & 1) w ^= ech[j][q];
        int p = 31 - __builtin_clz(w);
        for (int q = 0; q < i; q++) if ((ech[j][q] >> p) & 1) ech[j][q] ^= w;
        ech[j][i] = w; pivot[j][i] = p;
    }
}

static int domain_nonempty(int j) {
    if (curdim < m) return 1;  /* a fresh dimension is never forbidden */
    forbid(j);
    uint32_t N = 1u << curdim;
    for (uint32_t v = 1; v < N; v++)
        if (stamp[v] != gen && is_rep(j, v)) return 1;
    return 0;
}

static void print_solution(void) {
    printf("SOLUTION");
    for (int j = 0; j < s; j++) {
        printf(" [");
        for (int i = 0; i < depth[j]; i++) printf("%s%u", i ? "," : "", c[j][i]);
        printf("]");
    }
    printf("\n");
    fflush(stdout);
}

static int stopflag = 0;

static void search(int l, int j) {
    if (stopflag) return;
    nodes++;
    if (l >= k - 1 || l > maxlev) {
        solutions++;
        if (!quiet && solutions <= 5) print_solution();
        if (!allmode || solutions >= maxsol) stopflag = 1;
        return;
    }
    if (j == s) { search(l + 1, 0); return; }
    forbid(j);
    /* collect candidates now (stamp array is reused by deeper calls) */
    /* Symmetry breaking: all assigned vectors lie in V = span(e_0..e_{curdim-1}).
       The pointwise stabiliser of V in GL(m,2) is transitive on vectors outside V,
       and U_j^(l) <= V, so every candidate outside V is equivalent to e_curdim. */
    uint32_t N = 1u << curdim;
    uint32_t *cand = malloc(sizeof(uint32_t) * (N + 1));
    int nc = 0;
    for (uint32_t v = 1; v < N; v++)
        if (stamp[v] != gen && is_rep(j, v)) cand[nc++] = v;
    if (curdim < m) cand[nc++] = 1u << curdim;
    for (int a = 0; a < nc && !stopflag; a++) {
        int fresh = (cand[a] >> curdim) != 0;
        if (fresh) curdim++;
        push(j, cand[a]);
        int ok = 1;
        for (int q = j + 1; q < s && ok; q++) ok = domain_nonempty(q);
        if (ok) search(l, j + 1);
        pop(j);
        if (fresh) curdim--;
    }
    free(cand);
}

int main(int argc, char **argv) {
    for (int a = 1; a < argc; a++) {
        if (!strcmp(argv[a], "-L") && a + 1 < argc) maxlev = atoi(argv[++a]);
        else if (!strcmp(argv[a], "-a")) { allmode = 1; maxsol = 1LL << 62; }
        else if (!strcmp(argv[a], "-q")) quiet = 1;
        else if (!strcmp(argv[a], "-n") && a + 1 < argc) { allmode = 1; maxsol = atoll(argv[++a]); }
    }
    if (scanf("%d %d %d", &t, &m, &s) != 3) return 1;
    k = m - t;
    if (s > MAXS || k > MAXK || m > MAXM || k - 1 > 10) { fprintf(stderr, "too big\n"); return 1; }
    stamp = calloc((size_t)1 << m, sizeof(uint32_t));
    int N;
    if (scanf("%d", &N) != 1) return 1;
    long long found_cfg = 0, total_nodes = 0;
    for (int cfg = 0; cfg < N; cfg++) {
        for (int j = 0; j < s; j++) {
            unsigned v; if (scanf("%u", &v) != 1) return 1;
            depth[j] = 0; span[j][0] = 0; push(j, v);
        }
        /* sanity: level 0 must satisfy all compositions with parts <= 1 */
        int ok = 1;
        for (int j = 0; j < s && ok; j++) { if (c[j][0] == 0) ok = 0; }
        nodes = 0; solutions = 0; stopflag = 0;
        if (ok && k >= 2) {
            /* level-0 validity is checked by the generator; re-check here: */
            for (int j = 0; j < s && ok; j++) {
                depth[j] = 0; forbid(j); if (stamp[c[j][0]] == gen) ok = 0; depth[j] = 1;
            }
        }
        if (!ok) { printf("cfg %d INVALID level0\n", cfg); continue; }
        {   /* rank of level 0; generator puts H in the first rank(H) coordinates */
            uint32_t all = 0; for (int j = 0; j < s; j++) all |= c[j][0];
            curdim = 32 - __builtin_clz(all);
            uint32_t b[32]; int r = 0;
            for (int j = 0; j < s; j++) { uint32_t w = c[j][0];
                for (int q = 0; q < r; q++) if ((w ^ b[q]) < w) w ^= b[q];
                if (w) { b[r++] = w; for (int q = r - 1; q > 0 && b[q] > b[q-1]; q--) { uint32_t x=b[q]; b[q]=b[q-1]; b[q-1]=x; } } }
            if (r != curdim) { printf("cfg %d level0 not in prefix coordinates\n", cfg); continue; }
        }
        search(1, 0);
        total_nodes += nodes;
        if (solutions) found_cfg++;
        printf("cfg %d nodes %lld solutions %lld%s\n", cfg, nodes, solutions,
               (allmode && solutions >= maxsol) ? "+" : (!allmode && solutions ? "+" : ""));
        fflush(stdout);
    }
    printf("DONE maxlev=%d t=%d m=%d s=%d k=%d configs=%d configs_with_net=%lld total_nodes=%lld\n",
           maxlev, t, m, s, k, N, found_cfg, total_nodes);
    return 0;
}
