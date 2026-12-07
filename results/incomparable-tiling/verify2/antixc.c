/*
 * antixc.c -- second, separately designed decision procedure for tilings of a
 * W x H x D box by >= 2 pairwise incomparable integer boxes.
 *
 * Method (two stages, no shared code with src/inc3.c or src/xc3.c):
 *
 *  Stage 1. Enumerate every SET S of box types (sorted triples a<=b<=c) such that
 *    (i)   each type has a placement inside the container (some permutation of
 *          its sides is <= (W,H,D) coordinatewise), tested over all 6 perms;
 *    (ii)  the type of the container itself is excluded;
 *    (iii) the types are pairwise incomparable (neither fits in the other, tested
 *          from the definition over all 6 axis permutations; a type is
 *          comparable with itself, so all types in S are distinct);
 *    (iv)  the volumes sum to exactly W*H*D.
 *    Enumeration: types sorted by volume (descending); depth-first choice of
 *    increasing indices.  Two cuts, both sound: a type with volume larger than
 *    the remaining volume R is skipped; a branch is cut when the total volume of
 *    all still-allowed types (index >= current, incomparable with everything
 *    chosen) is < R.
 *
 *  Stage 2. For each candidate set S (k types) solve the exact cover problem
 *    items  = the W*H*D unit cells  +  one item per type in S   (all primary)
 *    options = every placement (orientation x position) of each type of S,
 *              covering its type item and its cells,
 *    with our own implementation of Knuth's Algorithm X / dancing links, MRV
 *    branching, counting ALL solutions.  No symmetry breaking.
 *
 *  Three counting filters (corner / edge / face) are evaluated for statistics
 *  and as a consistency check only: every set with a solution must pass them.
 *  The decision does NOT depend on them (every set is solved by DLX).
 *
 * Usage: antixc W H D [-s setsfile] [-p maxprint] [-q]
 *   -s FILE : write the candidate sets (one per line) to FILE
 *   -p N    : print up to N tilings as SOLUTION lines (default 3)
 *   -q      : do not print one line per set
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#define MAXSIDE 16
#define MAXTYPES 1000
#define MAXK 64

static int L[3];              /* container W,H,D */
static int NT;                /* number of admissible types */
static int TA[MAXTYPES][3];   /* sorted sides */
static int TV[MAXTYPES];      /* volume */
static unsigned char COMP[MAXTYPES][MAXTYPES]; /* comparability */

static const int PERM[6][3] = {{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};

/* does box p fit in box q (faces parallel)? straight from the definition */
static int fits(const int *p, const int *q) {
    for (int s = 0; s < 6; s++) {
        if (p[PERM[s][0]] <= q[0] && p[PERM[s][1]] <= q[1] && p[PERM[s][2]] <= q[2]) return 1;
    }
    return 0;
}

/* ---------------- counting filters (statistics / consistency only) -------- */
static long long ext_e(int i) { return L[i] > 1 ? 2 : 1; }
/* max over orientations of a type of: corners, edge cells, face cells */
static void type_max_contrib(int t, long long *mc, long long *me, long long *mf) {
    *mc = *me = *mf = 0;
    for (int s = 0; s < 6; s++) {
        int d[3] = {TA[t][PERM[s][0]], TA[t][PERM[s][1]], TA[t][PERM[s][2]]};
        if (d[0] > L[0] || d[1] > L[1] || d[2] > L[2]) continue;
        long long sm[3];
        for (int i = 0; i < 3; i++) sm[i] = (d[i] == L[i]) ? ext_e(i) : 1;
        long long c = sm[0] * sm[1] * sm[2];
        long long e = (long long)d[0] * sm[1] * sm[2] + (long long)d[1] * sm[0] * sm[2] + (long long)d[2] * sm[0] * sm[1];
        long long f = sm[0] * d[1] * d[2] + sm[1] * d[0] * d[2] + sm[2] * d[0] * d[1];
        if (c > *mc) *mc = c;
        if (e > *me) *me = e;
        if (f > *mf) *mf = f;
    }
}

/* ---------------- dancing links ---------------- */
typedef struct {
    int *Lf, *Rt, *Up, *Dn, *Col, *Row; /* node arrays; nodes 0..nitems are headers (0 = root) */
    int *Size;
    int nitems, nnodes, cap;
} DLX;

static void dlx_init(DLX *X, int nitems, int cap) {
    X->nitems = nitems; X->cap = cap;
    X->Lf = malloc(sizeof(int) * cap); X->Rt = malloc(sizeof(int) * cap);
    X->Up = malloc(sizeof(int) * cap); X->Dn = malloc(sizeof(int) * cap);
    X->Col = malloc(sizeof(int) * cap); X->Row = malloc(sizeof(int) * cap);
    X->Size = calloc(nitems + 1, sizeof(int));
    if (!X->Lf || !X->Rt || !X->Up || !X->Dn || !X->Col || !X->Row || !X->Size) { fprintf(stderr, "oom\n"); exit(2); }
    for (int i = 0; i <= nitems; i++) {
        X->Lf[i] = (i == 0) ? nitems : i - 1;
        X->Rt[i] = (i == nitems) ? 0 : i + 1;
        X->Up[i] = X->Dn[i] = i; X->Col[i] = i; X->Row[i] = -1;
    }
    X->nnodes = nitems + 1;
}
static void dlx_free(DLX *X) {
    free(X->Lf); free(X->Rt); free(X->Up); free(X->Dn); free(X->Col); free(X->Row); free(X->Size);
}
/* items are 1-based in the node array */
static void dlx_add_row(DLX *X, int row, const int *items, int n) {
    if (X->nnodes + n > X->cap) {
        int nc = X->cap * 2 + n;
        X->Lf = realloc(X->Lf, sizeof(int) * nc); X->Rt = realloc(X->Rt, sizeof(int) * nc);
        X->Up = realloc(X->Up, sizeof(int) * nc); X->Dn = realloc(X->Dn, sizeof(int) * nc);
        X->Col = realloc(X->Col, sizeof(int) * nc); X->Row = realloc(X->Row, sizeof(int) * nc);
        if (!X->Lf || !X->Rt || !X->Up || !X->Dn || !X->Col || !X->Row) { fprintf(stderr, "oom\n"); exit(2); }
        X->cap = nc;
    }
    int first = X->nnodes;
    for (int j = 0; j < n; j++) {
        int x = X->nnodes++;
        int c = items[j];
        X->Col[x] = c; X->Row[x] = row;
        X->Up[x] = X->Up[c]; X->Dn[x] = c; X->Dn[X->Up[c]] = x; X->Up[c] = x;
        X->Size[c]++;
        X->Lf[x] = (j == 0) ? x : x - 1;
        X->Rt[x] = first;
        if (j > 0) X->Rt[x - 1] = x;
        X->Lf[first] = x;
    }
}
static void cover(DLX *X, int c) {
    X->Rt[X->Lf[c]] = X->Rt[c]; X->Lf[X->Rt[c]] = X->Lf[c];
    for (int i = X->Dn[c]; i != c; i = X->Dn[i])
        for (int j = X->Rt[i]; j != i; j = X->Rt[j]) {
            X->Dn[X->Up[j]] = X->Dn[j]; X->Up[X->Dn[j]] = X->Up[j]; X->Size[X->Col[j]]--;
        }
}
static void uncover(DLX *X, int c) {
    for (int i = X->Up[c]; i != c; i = X->Up[i])
        for (int j = X->Lf[i]; j != i; j = X->Lf[j]) {
            X->Size[X->Col[j]]++; X->Dn[X->Up[j]] = j; X->Up[X->Dn[j]] = j;
        }
    X->Rt[X->Lf[c]] = c; X->Lf[X->Rt[c]] = c;
}

/* placement table for current set */
typedef struct { int t, x, y, z, dx, dy, dz; } Place;
static Place *PL; static int NPL, PLCAP;
static long long dlx_nodes, dlx_sols;
static int sol_rows[MAXK];
static long long print_left;
static int cur_k;

static void print_solution(int depth) {
    printf("SOLUTION #%lld (%d tiles):", dlx_sols, depth);
    for (int i = 0; i < depth; i++) {
        Place *p = &PL[sol_rows[i]];
        printf(" [%d,%d,%d;%d,%d,%d]", p->x, p->y, p->z, p->dx, p->dy, p->dz);
    }
    printf("\n");
}

static void search(DLX *X, int depth) {
    dlx_nodes++;
    if (X->Rt[0] == 0) {
        dlx_sols++;
        if (print_left > 0) { print_left--; print_solution(depth); }
        return;
    }
    int best = -1, bs = 1 << 30;
    for (int c = X->Rt[0]; c != 0; c = X->Rt[c])
        if (X->Size[c] < bs) { bs = X->Size[c]; best = c; if (bs == 0) break; }
    if (bs == 0) return;
    cover(X, best);
    for (int r = X->Dn[best]; r != best; r = X->Dn[r]) {
        sol_rows[depth] = X->Row[r];
        for (int j = X->Rt[r]; j != r; j = X->Rt[j]) cover(X, X->Col[j]);
        search(X, depth + 1);
        for (int j = X->Lf[r]; j != r; j = X->Lf[j]) uncover(X, X->Col[j]);
    }
    uncover(X, best);
}

/* solve exact cover for the set S[0..k-1] of type indices; returns #solutions */
static long long solve_set(const int *S, int k) {
    int W = L[0], H = L[1], Dd = L[2];
    int ncell = W * H * Dd;
    int nitems = ncell + k;
    DLX X; dlx_init(&X, nitems, 1 << 16);
    NPL = 0;
    int items[MAXSIDE * MAXSIDE * MAXSIDE + 1];
    for (int ti = 0; ti < k; ti++) {
        int t = S[ti];
        int seen[6][3]; int nseen = 0;
        for (int s = 0; s < 6; s++) {
            int d[3] = {TA[t][PERM[s][0]], TA[t][PERM[s][1]], TA[t][PERM[s][2]]};
            int dup = 0;
            for (int u = 0; u < nseen; u++) if (seen[u][0] == d[0] && seen[u][1] == d[1] && seen[u][2] == d[2]) dup = 1;
            if (dup) continue;
            memcpy(seen[nseen++], d, sizeof d);
            if (d[0] > W || d[1] > H || d[2] > Dd) continue;
            for (int z = 0; z + d[2] <= Dd; z++)
                for (int y = 0; y + d[1] <= H; y++)
                    for (int x = 0; x + d[0] <= W; x++) {
                        if (NPL == PLCAP) { PLCAP = PLCAP ? 2 * PLCAP : 4096; PL = realloc(PL, sizeof(Place) * PLCAP); }
                        Place *p = &PL[NPL];
                        p->t = ti; p->x = x; p->y = y; p->z = z; p->dx = d[0]; p->dy = d[1]; p->dz = d[2];
                        int n = 0;
                        items[n++] = ncell + ti + 1;
                        for (int c = z; c < z + d[2]; c++)
                            for (int b = y; b < y + d[1]; b++)
                                for (int a = x; a < x + d[0]; a++)
                                    items[n++] = 1 + a + W * (b + H * c);
                        dlx_add_row(&X, NPL, items, n);
                        NPL++;
                    }
        }
    }
    dlx_sols = 0;
    cur_k = k;
    search(&X, 0);
    dlx_free(&X);
    return dlx_sols;
}

/* ---------------- stage 1: enumeration of candidate sets ---------------- */
static int chosen[MAXK];
static long long enum_nodes, nsets, nsets_tileable, total_tilings;
static long long nsolved, pass_c, pass_e, pass_f, pass_all, filter_inconsistent;
static long long MC[MAXTYPES], ME[MAXTYPES], MF[MAXTYPES];
static long long TGT_C, TGT_E, TGT_F;
static FILE *setsf;
static int stop_now;
static int quiet, only_filtered, stop_first;
static long long hist_k[MAXK];

static void handle_set(int k) {
    nsets++;
    hist_k[k]++;
    long long sc = 0, se = 0, sf = 0;
    for (int i = 0; i < k; i++) { sc += MC[chosen[i]]; se += ME[chosen[i]]; sf += MF[chosen[i]]; }
    int okc = sc >= TGT_C, oke = se >= TGT_E, okf = sf >= TGT_F;
    pass_c += okc; pass_e += oke; pass_f += okf; pass_all += (okc && oke && okf);
    if (setsf) {
        fprintf(setsf, "%d", k);
        for (int i = 0; i < k; i++) fprintf(setsf, " %dx%dx%d", TA[chosen[i]][0], TA[chosen[i]][1], TA[chosen[i]][2]);
        fprintf(setsf, "\n");
    }
    if (only_filtered && !(okc && oke && okf)) return;
    long long before = dlx_nodes;
    long long ns = solve_set(chosen, k);
    if (ns > 0) {
        nsets_tileable++;
        total_tilings += ns;
        if (!(okc && oke && okf)) filter_inconsistent++;
    }
    nsolved++;
    if (!quiet) {
        printf("SET k=%d", k);
        for (int i = 0; i < k; i++) printf(" %dx%dx%d", TA[chosen[i]][0], TA[chosen[i]][1], TA[chosen[i]][2]);
        printf(" | filt c=%d e=%d f=%d | placements=%d dlxnodes=%lld tilings=%lld\n", okc, oke, okf, NPL, dlx_nodes - before, ns);
        fflush(stdout);
    }
    if (stop_first && ns > 0) stop_now = 1;
}

static void enumerate(int start, long long R, int k, const unsigned char *allowed) {
    enum_nodes++;
    if (stop_now) return;
    if (R == 0) { if (k >= 1) handle_set(k); return; }
    long long avail = 0;
    for (int j = start; j < NT; j++) if (allowed[j]) avail += TV[j];
    if (avail < R) return;
    if (k >= MAXK) { fprintf(stderr, "MAXK exceeded\n"); exit(3); }
    unsigned char *na = malloc(NT);
    for (int j = start; j < NT; j++) {
        if (!allowed[j] || TV[j] > R) continue;
        for (int i = 0; i < NT; i++) na[i] = allowed[i] && !COMP[j][i];
        chosen[k] = j;
        enumerate(j + 1, R - TV[j], k + 1, na);
    }
    free(na);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s W H D [-s setsfile] [-p maxprint] [-q]\n", argv[0]); return 1; }
    L[0] = atoi(argv[1]); L[1] = atoi(argv[2]); L[2] = atoi(argv[3]);
    print_left = 3;
    for (int a = 4; a < argc; a++) {
        if (!strcmp(argv[a], "-s") && a + 1 < argc) { setsf = fopen(argv[++a], "w"); if (!setsf) { perror("sets"); return 1; } }
        else if (!strcmp(argv[a], "-p") && a + 1 < argc) print_left = atoll(argv[++a]);
        else if (!strcmp(argv[a], "-q")) quiet = 1;
        else if (!strcmp(argv[a], "-f")) only_filtered = 1;
        else if (!strcmp(argv[a], "-x")) stop_first = 1;
        else { fprintf(stderr, "bad arg %s\n", argv[a]); return 1; }
    }
    for (int i = 0; i < 3; i++) if (L[i] < 1 || L[i] > MAXSIDE) { fprintf(stderr, "side out of range\n"); return 1; }
    clock_t t0 = clock();
    int M = L[0]; if (L[1] > M) M = L[1]; if (L[2] > M) M = L[2];
    int cont[3] = {L[0], L[1], L[2]};
    NT = 0;
    for (int a = 1; a <= M; a++) for (int b = a; b <= M; b++) for (int c = b; c <= M; c++) {
        int t[3] = {a, b, c};
        if (!fits(t, cont)) continue;                       /* (i) */
        if (fits(cont, t)) continue;                        /* (ii): t has the container's type */
        if (NT >= MAXTYPES) { fprintf(stderr, "too many types\n"); return 1; }
        TA[NT][0] = a; TA[NT][1] = b; TA[NT][2] = c; TV[NT] = a * b * c; NT++;
    }
    /* stable sort by volume descending (insertion sort) */
    for (int i = 1; i < NT; i++) {
        int x[3] = {TA[i][0], TA[i][1], TA[i][2]}, v = TV[i], j = i - 1;
        while (j >= 0 && TV[j] < v) { memcpy(TA[j + 1], TA[j], sizeof x); TV[j + 1] = TV[j]; j--; }
        memcpy(TA[j + 1], x, sizeof x); TV[j + 1] = v;
    }
    for (int i = 0; i < NT; i++) for (int j = 0; j < NT; j++)
        COMP[i][j] = fits(TA[i], TA[j]) || fits(TA[j], TA[i]);   /* (iii) */
    for (int i = 0; i < NT; i++) type_max_contrib(i, &MC[i], &ME[i], &MF[i]);
    TGT_C = ext_e(0) * ext_e(1) * ext_e(2);
    TGT_E = L[0] * ext_e(1) * ext_e(2) + L[1] * ext_e(0) * ext_e(2) + L[2] * ext_e(0) * ext_e(1);
    TGT_F = ext_e(0) * L[1] * L[2] + ext_e(1) * L[0] * L[2] + ext_e(2) * L[0] * L[1];
    unsigned char *all = malloc(NT);
    memset(all, 1, NT);
    if (!quiet) printf("BOX %dx%dx%d types=%d\n", L[0], L[1], L[2], NT);
    enumerate(0, (long long)L[0] * L[1] * L[2], 0, all);
    double secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
    printf("KHIST");
    for (int k = 0; k < MAXK; k++) if (hist_k[k]) printf(" k%d=%lld", k, hist_k[k]);
    printf("\n");
    printf("RESULT2 W=%d H=%d D=%d types=%d enumnodes=%lld sets=%lld pass_corner=%lld pass_edge=%lld pass_face=%lld pass_all=%lld "
           "solved_sets=%lld tileable_sets=%lld tilings=%lld dlxnodes=%lld filter_inconsistent=%lld%s time=%.2fs -> %s\n",
           L[0], L[1], L[2], NT, enum_nodes, nsets, pass_c, pass_e, pass_f, pass_all,
           nsolved, nsets_tileable, total_tilings, dlx_nodes, filter_inconsistent, stop_now ? " STOPPED_AT_FIRST" : "", secs, total_tilings ? "YES" : "NO");
    if (setsf) fclose(setsf);
    return 0;
}
