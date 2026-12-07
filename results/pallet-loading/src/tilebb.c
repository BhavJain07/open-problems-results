/*
 * tilebb: exact decision procedure for the manufacturer's pallet loading problem.
 *
 * Question: can N boxes of size l x w (rotations allowed) be packed in an L x W pallet?
 * Equivalent (when N*l*w <= L*W): can the L x W grid be covered by non-overlapping boxes
 * plus at most B = L*W - N*l*w unit "waste" cells?  (Any packing of >= N boxes, with
 * the uncovered cells declared waste, has <= B waste cells once we drop extra boxes.)
 *
 * Search: first-empty-cell DFS in column-major order (x outer, y inner).  The set of
 * covered cells is always a "profile": row y is covered exactly on [0, prof[y]).
 * At the first empty cell (x0,y0) = (min prof, lowest row attaining it) branch on:
 *   - box l along x / w along y with lower-left corner (x0,y0)
 *   - box w along x / l along y with lower-left corner (x0,y0)
 *   - declare cell (x0,y0) waste
 * Completeness: in any target packing, the box (or waste cell) covering the first empty
 * cell has its lower-left corner there (all earlier cells are covered by already placed
 * boxes of the same packing).
 *
 * Pruning (lower bounds on future waste, both valid, max is used):
 *   rows:    row y has R = L - prof[y] empty cells, contiguous; future boxes cut it into
 *            segments of length l or w, so waste >= R - KL(R), KL(R)=max{a l + b w <= R}.
 *   columns: in column x, each maximal run of r empty cells gets waste >= r - KW(r).
 * Memo: transposition table keyed by a 128-bit Zobrist hash of the profile, storing the
 * smallest waste with which the state was fully refuted (failure with waste u implies
 * failure with any waste >= u).  Optional (-x) exact mode stores the full profile.
 *
 * Usage: tilebb L W l w N [memo_log2] [node_limit] [-x] [-t]
 *   -t : transpose (scan along the other axis)
 * Output: SAT + packing, UNSAT, or UNKNOWN (node limit).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <math.h>
#include <complex.h>

#define MAXD 512
static int L, W, l, w, N, B;
static int prof[MAXD];
static int KL[MAXD], KW[MAXD];
static uint64_t Z1[MAXD][MAXD], Z2[MAXD][MAXD];
static uint64_t h1, h2, m1, m2; /* m*: hash of the y-mirrored profile */
static uint64_t k1, k2; static int kmir; /* canonical key of current state */
static long long nodes = 0, node_limit = -1;
/* Barnes-type character bounds: f(x,y) = zeta^x eta^y with zero sum over every box placement.
   Since placed boxes contribute 0, S_f(remaining region) = S_f(pallet) - sum_{waste cells} f,
   and the remaining waste r satisfies r >= |S_f| because |f| = 1. */
#define MAXF 2048
static int nf = 0; static double complex S[MAXF]; static double complex *ZX[MAXF], *ZY[MAXF];
static int use_char = 1;
/* raster normalisation: allowX[x], allowY[o][y] (o = orientation) */
static int rmode = 0; /* 0 none, 1 raster x & y (no mirror memo), 2 raster x & mirror-closed y */
static unsigned char allowX[MAXD], allowY[2][MAXD], inRL[MAXD], inRW[MAXD];
static void raster_set(int D, unsigned char *out) {
    unsigned char X[MAXD]; memset(X, 0, sizeof X);
    for (int a = 0; a * l <= D; a++) for (int b = 0; a * l + b * w <= D; b++) X[a * l + b * w] = 1;
    memset(out, 0, MAXD);
    for (int x = 0; x <= D; x++) if (X[x]) { int z = D - x; while (!X[z]) z--; out[z] = 1; }
}
static int char_ok(int budget) {
    for (int k = 0; k < nf; k++) if (cabs(S[k]) > budget + 1e-7) return 0;
    return 1;
}
static void char_add(int x, int y, double sgn) { for (int k = 0; k < nf; k++) S[k] += sgn * ZX[k][x] * ZY[k][y]; }
static void build_chars(void) {
    /* candidate roots: orders dividing l or w (excluding order 1), plus 1 */
    double complex roots[256]; int ordl[256], ordw[256], nr = 0;
    int cand[2] = {l, w};
    for (int c = 0; c < 2; c++) for (int p = 0; p < cand[c]; p++) {
        double complex z = cexp(2 * M_PI * I * p / cand[c]);
        int dup = 0; for (int r = 0; r < nr; r++) if (cabs(roots[r] - z) < 1e-9) dup = 1;
        if (!dup) roots[nr++] = z;
    }
    for (int r = 0; r < nr; r++) {
        double complex z = roots[r];
        ordl[r] = (cabs(z - 1) > 1e-9) && (cabs(cpow(z, l) - 1) < 1e-9);
        ordw[r] = (cabs(z - 1) > 1e-9) && (cabs(cpow(z, w) - 1) < 1e-9);
    }
    for (int a = 0; a < nr; a++) for (int b = 0; b < nr; b++) {
        int killA = ordl[a] || ordw[b];  /* box l along x, w along y */
        int killB = ordw[a] || ordl[b];  /* box w along x, l along y */
        if (!(killA && killB) || nf >= MAXF) continue;
        ZX[nf] = malloc(sizeof(double complex) * (L + 1)); ZY[nf] = malloc(sizeof(double complex) * (W + 1));
        for (int x = 0; x <= L; x++) ZX[nf][x] = cpow(roots[a], x);
        for (int y = 0; y <= W; y++) ZY[nf][y] = cpow(roots[b], y);
        double complex tot = 0;
        for (int x = 0; x < L; x++) for (int y = 0; y < W; y++) tot += ZX[nf][x] * ZY[nf][y];
        S[nf] = tot; nf++;
    }
}
static int exact_mode = 0;

typedef struct { uint64_t a, b; int16_t waste; int16_t used; int32_t work; uint16_t *p; } entry;
static entry *tab; static uint64_t tabmask; static long long stored = 0;

/* placement stack for solution output */
static int sx[4096], sy[4096], sdx[4096], sdy[4096], sp = 0;

static uint64_t rng = 88172645463325252ULL;
static uint64_t xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

static void knap(int D, int *K) {
    for (int r = 0; r <= D; r++) {
        int best = 0;
        for (int a = 0; a * l <= r; a++) { int b = (r - a * l) / w; int v = a * l + b * w; if (v > best) best = v; }
        K[r] = best;
    }
}

static int rowLB(void) {
    int s = 0;
    for (int y = 0; y < W; y++) { int R = L - prof[y]; s += R - KL[R]; }
    return s;
}

static int colLB(int x0) {
    int s = 0, xmax = 0;
    for (int y = 0; y < W; y++) if (prof[y] > xmax) xmax = prof[y];
    for (int x = x0; x < xmax; x++) {
        int run = 0;
        for (int y = 0; y < W; y++) {
            if (prof[y] <= x) run++;
            else { if (run) { s += run - KW[run]; run = 0; } }
        }
        if (run) s += run - KW[run];
    }
    s += (L - xmax) * (W - KW[W]);
    return s;
}

static void canon(void) {
    if (rmode == 1) { k1 = h1; k2 = h2; kmir = 0; return; }
    if (m1 < h1 || (m1 == h1 && m2 < h2)) { k1 = m1; k2 = m2; kmir = 1; } else { k1 = h1; k2 = h2; kmir = 0; }
}
static int same_profile(entry *e) {
    /* exact mode: compare stored canonical profile with current profile in canonical orientation */
    for (int y = 0; y < W; y++) { int v = kmir ? prof[W - 1 - y] : prof[y]; if (e->p[y] != v) return 0; }
    return 1;
}
/* find entry for current canonical key; if absent return a slot to (maybe) write, flagged by *found=0 */
static entry *lookup(int *found) {
    uint64_t i = k1 & tabmask; entry *victim = NULL;
    for (int k = 0; k < 8; k++) {
        entry *e = &tab[(i + k) & tabmask];
        if (!e->used) { *found = 0; return victim ? victim : e; }
        if (e->a == k1 && e->b == k2 && (!exact_mode || same_profile(e))) { *found = 1; return e; }
        if (!victim || e->work < victim->work) victim = e;
    }
    *found = 0; return victim;
}

static int dfs(int waste) {
    nodes++;
    if (node_limit > 0 && nodes > node_limit) return -1;
    int x0 = L, y0 = -1;
    for (int y = 0; y < W; y++) if (prof[y] < x0) { x0 = prof[y]; y0 = y; }
    if (x0 == L) return 1; /* everything covered */
    int budget = B - waste;
    int lb = rowLB();
    if (lb > budget) return 0;
    int lb2 = colLB(x0);
    if (lb2 > budget) return 0;
    canon();
    int found; entry *e = lookup(&found);
    if (found && waste >= e->waste) return 0;
    long long nodes0 = nodes;
    int orient[2][2] = {{l, w}, {w, l}};
    for (int o = 0; o < 2; o++) {
        int dx = orient[o][0], dy = orient[o][1];
        if (x0 + dx > L || y0 + dy > W) continue;
        if (rmode && (!allowX[x0] || !allowY[o][y0])) continue;
        int ok = 1;
        for (int y = y0; y < y0 + dy; y++) if (prof[y] != x0) { ok = 0; break; }
        if (!ok) continue;
        for (int y = y0; y < y0 + dy; y++) { h1 ^= Z1[y][x0] ^ Z1[y][x0 + dx]; h2 ^= Z2[y][x0] ^ Z2[y][x0 + dx]; m1 ^= Z1[W-1-y][x0] ^ Z1[W-1-y][x0 + dx]; m2 ^= Z2[W-1-y][x0] ^ Z2[W-1-y][x0 + dx]; prof[y] = x0 + dx; }
        sx[sp] = x0; sy[sp] = y0; sdx[sp] = dx; sdy[sp] = dy; sp++;
        int r = dfs(waste);
        if (r != 0) return r;
        sp--;
        for (int y = y0; y < y0 + dy; y++) { h1 ^= Z1[y][x0] ^ Z1[y][x0 + dx]; h2 ^= Z2[y][x0] ^ Z2[y][x0 + dx]; m1 ^= Z1[W-1-y][x0] ^ Z1[W-1-y][x0 + dx]; m2 ^= Z2[W-1-y][x0] ^ Z2[W-1-y][x0 + dx]; prof[y] = x0; }
    }
    if (budget > 0) {
        if (use_char) { char_add(x0, y0, -1.0); if (!char_ok(budget - 1)) { char_add(x0, y0, 1.0); goto refuted; } }
        h1 ^= Z1[y0][x0] ^ Z1[y0][x0 + 1]; h2 ^= Z2[y0][x0] ^ Z2[y0][x0 + 1]; m1 ^= Z1[W-1-y0][x0] ^ Z1[W-1-y0][x0 + 1]; m2 ^= Z2[W-1-y0][x0] ^ Z2[W-1-y0][x0 + 1]; prof[y0] = x0 + 1;
        int r = dfs(waste + 1);
        if (r != 0) return r;
        h1 ^= Z1[y0][x0] ^ Z1[y0][x0 + 1]; h2 ^= Z2[y0][x0] ^ Z2[y0][x0 + 1]; m1 ^= Z1[W-1-y0][x0] ^ Z1[W-1-y0][x0 + 1]; m2 ^= Z2[W-1-y0][x0] ^ Z2[W-1-y0][x0 + 1]; prof[y0] = x0;
        if (use_char) char_add(x0, y0, 1.0);
    }
  refuted:
    /* refuted with this waste: record (canonical key; profile was restored) */
    canon();
    e = lookup(&found);
    long long work = nodes - nodes0; if (work > 2000000000LL) work = 2000000000LL;
    if (found) { if (waste < e->waste) e->waste = waste; if (work > e->work) e->work = (int32_t)work; }
    else if (e && (!e->used || e->work < work)) {
        if (!e->used) stored++;
        e->used = 1; e->a = k1; e->b = k2; e->waste = waste; e->work = (int32_t)work;
        if (exact_mode) { if (!e->p) e->p = malloc(sizeof(uint16_t) * W); for (int y = 0; y < W; y++) e->p[y] = kmir ? prof[W - 1 - y] : prof[y]; }
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: tilebb L W l w N [memo_log2] [node_limit] [-x] [-t]\n"); return 2; }
    L = atoi(argv[1]); W = atoi(argv[2]); l = atoi(argv[3]); w = atoi(argv[4]); N = atoi(argv[5]);
    int mlog = argc > 6 ? atoi(argv[6]) : 22;
    if (argc > 7) node_limit = atoll(argv[7]);
    int transpose = 0;
    for (int i = 6; i < argc; i++) { if (!strcmp(argv[i], "-x")) exact_mode = 1; if (!strcmp(argv[i], "-t")) transpose = 1; if (!strcmp(argv[i], "-c")) use_char = 0; if (!strcmp(argv[i], "-r")) rmode = 1; if (!strcmp(argv[i], "-R")) rmode = 2; }
    if (transpose) { int t = L; L = W; W = t; }
    if (L >= MAXD - 1 || W >= MAXD - 1) { fprintf(stderr, "too big\n"); return 2; }
    B = L * W - N * l * w;
    if (B < 0) { printf("UNSAT area\n"); return 0; }
    knap(L, KL); knap(W, KW);
    raster_set(L, inRL); raster_set(W, inRW);
    for (int x = 0; x <= L; x++) allowX[x] = inRL[x];
    { int hgt[2] = {w, l};
      for (int o = 0; o < 2; o++) for (int y = 0; y <= W; y++) {
        allowY[o][y] = inRW[y];
        if (rmode == 2 && W - hgt[o] - y >= 0 && inRW[W - hgt[o] - y]) allowY[o][y] = 1;
      } }
    if (use_char) { build_chars(); if (!char_ok(B)) { printf("UNSAT root-character L=%d W=%d l=%d w=%d N=%d B=%d\n", L, W, l, w, N, B); return 0; } }
    for (int y = 0; y < W; y++) for (int x = 0; x <= L; x++) { Z1[y][x] = xr(); Z2[y][x] = xr(); }
    h1 = h2 = 0;
    for (int y = 0; y < W; y++) { prof[y] = 0; h1 ^= Z1[y][0]; h2 ^= Z2[y][0]; }
    m1 = h1; m2 = h2;
    tabmask = (1ULL << mlog) - 1;
    tab = calloc(1ULL << mlog, sizeof(entry));
    clock_t c0 = clock();
    int r = dfs(0);
    double t = (double)(clock() - c0) / CLOCKS_PER_SEC;
    printf("%s L=%d W=%d l=%d w=%d N=%d B=%d nodes=%lld stored=%lld cpu=%.2f%s%s\n",
           r == 1 ? "SAT" : (r == 0 ? "UNSAT" : "UNKNOWN"), L, W, l, w, N, B, nodes, stored, t,
           transpose ? " transposed" : "", exact_mode ? " exact" : "");
    if (rmode) printf("# rmode=%d\n", rmode);
    if (r == 1) {
        int nb = 0; for (int i = 0; i < sp; i++) nb++;
        printf("BOXES %d\n", nb);
        for (int i = 0; i < sp; i++) printf("%d %d %d %d\n", sx[i], sy[i], sdx[i], sdy[i]);
    }
    return 0;
}
