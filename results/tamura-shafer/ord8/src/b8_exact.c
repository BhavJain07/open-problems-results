/* b8_exact.c -- Program B8, pass 2/3 (independent of A8: own decoder, own S-iso, own exact P-search, no nauty).
 * Groups B8 records by invariant; within a group, merges S-level isomorphic members (self-dual pairs),
 * then for every pair of distinct classes decides P(S) ~= P(T) by a complete backtracking search with
 * joint equitable refinement (individualise first element of the smallest non-singleton cell of P(S), try
 * every element of the matching cell of P(T)); any isomorphism found is verified entry by entry.
 * Usage: b8_exact <datadir> <diag_index> recs... */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <zlib.h>
typedef struct { uint64_t a, b; uint32_t nr; uint8_t tr, pad[3]; } recB;
static int cmpB(const void *p, const void *q) { const recB *x = p, *y = q; if (x->a != y->a) return x->a < y->a ? -1 : 1; if (x->b != y->b) return x->b < y->b ? -1 : 1; if (x->nr != y->nr) return x->nr < y->nr ? -1 : 1; return x->tr - y->tr; }
/* ---------- decoder (literal GAP transcription) for selected indices ---------- */
static uint32_t *want; static long nwant; static uint8_t *wtab;
static int cmp32(const void *a, const void *b) { uint32_t x = *(const uint32_t*)a, y = *(const uint32_t*)b; return (x > y) - (x < y); }
static long wpos(uint32_t g) { long lo = 0, hi = nwant - 1; while (lo <= hi) { long m = (lo + hi) >> 1; if (want[m] == g) return m; if (want[m] < g) lo = m + 1; else hi = m - 1; } return -1; }
static void load_wanted(const char *dir, const char *idx) {
    FILE *ix = fopen(idx, "r"); char dg[16]; long e0, e1;
    while (fscanf(ix, "%15s %ld %ld", dg, &e0, &e1) == 3) {
        long first = -1; { long lo = 0, hi = nwant; while (lo < hi) { long m = (lo + hi) >> 1; if (want[m] < e0) lo = m + 1; else hi = m; } first = lo; }
        if (first >= nwant || want[first] >= e1) continue;
        long cnt = e1 - e0; char path[1024]; snprintf(path, sizeof path, "%s/8diag%s.gl.gz", dir, dg);
        gzFile gz = gzopen(path, "rb"); char *hdr = malloc(4096); gzgets(gz, hdr, 4096); free(hdr);
        char *L[57]; for (int l = 1; l <= 56; l++) { L[l] = malloc(cnt + 16); gzgets(gz, L[l], (int)cnt + 16); } gzclose(gz);
        int diag[9]; for (int i = 1; i <= 8; i++) diag[i] = dg[i-1] - '0';
        for (long w = first; w < nwant && want[w] < e1; w++) {
            long nr = want[w] - e0; int flat[65]; flat[1] = 1;
            for (int i = 1; i <= 7; i++) { for (int k = 1; k <= 8; k++) flat[1 + k + 9*(i-1)] = (unsigned char)L[k + 8*(i-1)][nr] - 47; flat[1 + 9*i] = diag[i+1]; }
            for (int r = 1; r <= 8; r++) for (int c = 1; c <= 8; c++) wtab[w*64 + (r-1)*8 + (c-1)] = flat[(r-1)*8 + c] - 1;
        }
        for (int l = 1; l <= 56; l++) free(L[l]);
    }
    fclose(ix);
}
static void tableof(uint32_t g, int tr, int t[8][8]) { const uint8_t *s = wtab + 64*wpos(g); for (int r = 0; r < 8; r++) for (int c = 0; c < 8; c++) t[r][c] = tr ? s[c*8+r] : s[r*8+c]; }
/* ---------- S-level isomorphism with element invariants ---------- */
static int einv(int t[8][8], int x) { int idem = t[x][x] == x, r = 0, c = 0, f = 0; for (int y = 0; y < 8; y++) { r += t[x][y] == x; c += t[y][x] == x; for (int w = 0; w < 8; w++) f += t[y][w] == x; } return idem | r << 1 | c << 5 | f << 9; }
static int (*sa)[8], (*sb)[8]; static int ia[8], ib[8], m8[8], u8[8];
static int sbt(int i) {
    if (i == 8) { for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) if (m8[sa[x][y]] != sb[m8[x]][m8[y]]) return 0; return 1; }
    for (int v = 0; v < 8; v++) if (!u8[v] && ia[i] == ib[v]) { m8[i] = v; u8[v] = 1; if (sbt(i+1)) { u8[v] = 0; return 1; } u8[v] = 0; }
    return 0;
}
static int siso(int a[8][8], int b[8][8]) { sa = a; sb = b; for (int x = 0; x < 8; x++) { ia[x] = einv(a, x); ib[x] = einv(b, x); } memset(u8, 0, sizeof u8); return sbt(0); }
/* ---------- P(S) by direct definition ---------- */
static void powertab(int t[8][8], uint8_t P[256][256]) {
    for (int X = 1; X < 256; X++) for (int Y = 1; Y < 256; Y++) { int r = 0; for (int x = 0; x < 8; x++) if (X >> x & 1) for (int y = 0; y < 8; y++) if (Y >> y & 1) r |= 1 << t[x][y]; P[X][Y] = r; }
}
/* ---------- exact search ---------- */
#define M 255
static uint8_t A[256][256], B[256][256];
static long nodes, pruned;
/* joint refinement: colours ca (on A) and cb (on B), refine until stable; return 0 if histograms differ */
static uint64_t mixx(uint64_t x) { x ^= x >> 31; x *= 0x7fb5d329728ea185ULL; x ^= x >> 27; x *= 0x81dadef4bc2dd44dULL; x ^= x >> 33; return x; }
static int cmpu(const void *a, const void *b) { uint64_t x = *(const uint64_t*)a, y = *(const uint64_t*)b; return (x > y) - (x < y); }
/* exact refinement via sorted signature vectors compared jointly */
static uint64_t sg[2][256][1 + 2*255]; static int ord_[512];
static int cmpsg(const void *a, const void *b) { int i = *(const int*)a, j = *(const int*)b; return memcmp(sg[i >> 8][i & 255], sg[j >> 8][j & 255], sizeof(sg[0][0])) ; }
static int refine(int *ca, int *cb) {
    int ncol = -1;
    for (;;) {
        for (int s = 0; s < 2; s++) { uint8_t (*P)[256] = s ? B : A; int *c = s ? cb : ca;
            for (int X = 1; X <= M; X++) { uint64_t *v = sg[s][X]; v[0] = c[X]; uint64_t l[255], r[255];
                for (int Y = 1; Y <= M; Y++) { l[Y-1] = (uint64_t)c[Y] << 32 | c[P[X][Y]]; r[Y-1] = (uint64_t)c[Y] << 32 | c[P[Y][X]]; }
                qsort(l, 255, 8, cmpu); qsort(r, 255, 8, cmpu); memcpy(v + 1, l, sizeof l); memcpy(v + 256, r, sizeof r); } }
        /* note: sg compare uses memcmp of uint64 arrays: a consistent total order (byte order), fine for equality classes */
        int k = 0; for (int X = 1; X <= M; X++) { ord_[k++] = X; ord_[k++] = 256 + X; }
        qsort(ord_, 510, sizeof(int), cmpsg);
        int nc = 0, newc[512]; for (int i = 0; i < 510; i++) { if (i && cmpsg(&ord_[i-1], &ord_[i])) nc++; newc[ord_[i]] = nc; } nc++;
        int ha[512] = {0}, hb[512] = {0};
        for (int X = 1; X <= M; X++) { ca[X] = newc[X]; cb[X] = newc[256 + X]; ha[ca[X]]++; hb[cb[X]]++; }
        if (memcmp(ha, hb, sizeof ha)) return 0;
        if (nc == ncol) return 1; ncol = nc;
    }
}
static int found;
/* free twins in B: same row and same column, and not a product value in B.  For such y, y' the
 * transposition (y y') is an automorphism of B (paper, Lemma 3.1).  If neither is individualised on the
 * current branch it fixes the branch, and the colouring is computed equivariantly, so the subtree for y'
 * is the image of the subtree for y: if y was tried (and failed), y' can be skipped. */
static int bprod[256], btwin[256][256];
static void prep_twins(void) {
    for (int X = 1; X <= M; X++) bprod[X] = 0;
    for (int X = 1; X <= M; X++) for (int Y = 1; Y <= M; Y++) bprod[B[X][Y]] = 1;
    for (int y = 1; y <= M; y++) for (int w = y; w <= M; w++) { int t = !bprod[y] && !bprod[w];
        for (int X = 1; X <= M && t; X++) if (B[y][X] != B[w][X] || B[X][y] != B[X][w]) t = 0;
        btwin[y][w] = btwin[w][y] = t; }
}
static int indiv[256];
static int verify(int *ca, int *cb) {
    int map[256]; for (int X = 1; X <= M; X++) { map[X] = -1; for (int Y = 1; Y <= M; Y++) if (cb[Y] == ca[X]) { map[X] = Y; break; } }
    for (int X = 1; X <= M; X++) for (int Y = 1; Y <= M; Y++) if (map[A[X][Y]] != B[map[X]][map[Y]]) return 0;
    return 1;
}
static void search(int *ca0, int *cb0, int depth) {
    if (found) return; nodes++;
    int ca[256], cb[256]; memcpy(ca, ca0, sizeof ca); memcpy(cb, cb0, sizeof cb);
    if (!refine(ca, cb)) return;
    int cnt[512] = {0}, maxc = 0; for (int X = 1; X <= M; X++) { cnt[ca[X]]++; if (ca[X] > maxc) maxc = ca[X]; }
    int best = -1; for (int c = 0; c <= maxc; c++) if (cnt[c] > 1 && (best < 0 || cnt[c] < cnt[best])) best = c;
    if (best < 0) { if (verify(ca, cb)) found = 1; return; }
    int x = -1; for (int X = 1; X <= M; X++) if (ca[X] == best) { x = X; break; }
    int tried[256], nt = 0;
    for (int Y = 1; Y <= M && !found; Y++) if (cb[Y] == best) {
        int skip = 0;
        if (!indiv[Y]) for (int i = 0; i < nt && !skip; i++) if (!indiv[tried[i]] && btwin[tried[i]][Y]) skip = 1;
        if (skip) { pruned++; continue; }
        tried[nt++] = Y;
        int na[256], nb[256]; memcpy(na, ca, sizeof na); memcpy(nb, cb, sizeof nb);
        na[x] = 600 + depth; nb[Y] = 600 + depth;   /* individualise (fresh colour, same on both sides) */
        indiv[Y] = 1; search(na, nb, depth + 1); indiv[Y] = 0;
    }
}
/* exact element profile (iso-invariant): [X^2=X], index, period, |XQ|, |QX|, |XQX|, #sqrt, #factorisations,
 * #commuting, #{Y: XYX = X}, #{Y: XY = Y = YX}.  Joint ranking gives the initial colouring of the search. */
static void profile(uint8_t P[256][256], int prof[256][11]) {
    int fac[256] = {0}, sq[256] = {0};
    for (int Y = 1; Y <= M; Y++) { sq[P[Y][Y]]++; for (int Z = 1; Z <= M; Z++) fac[P[Y][Z]]++; }
    for (int X = 1; X <= M; X++) {
        char r[256] = {0}, c[256] = {0}, x3[256] = {0}; int nr = 0, nc = 0, nx = 0, com = 0, reg = 0, tid = 0;
        for (int Y = 1; Y <= M; Y++) { int v = P[X][Y], w = P[Y][X], u = P[v][X];
            if (!r[v]) { r[v] = 1; nr++; } if (!c[w]) { c[w] = 1; nc++; } if (!x3[u]) { x3[u] = 1; nx++; }
            com += v == w; reg += u == X; tid += (v == Y && w == Y); }
        int pos[256]; for (int i = 0; i < 256; i++) pos[i] = -1; int Z = X, t = 0; while (pos[Z] < 0) { pos[Z] = t++; Z = P[Z][X]; }
        int v[11] = { P[X][X] == X, pos[Z] + 1, t - pos[Z], nr, nc, nx, sq[X], fac[X], com, reg, tid };
        memcpy(prof[X], v, sizeof v);
    }
}
static int PA_[256][11], PB_[256][11];
static int P_iso(void) {
    int ca[256], cb[256]; for (int i = 0; i < 256; i++) { ca[i] = cb[i] = 0; indiv[i] = 0; }
    profile(A, PA_); profile(B, PB_);
    /* joint ranks of profiles (exact) */
    int all[510][12], k = 0;
    for (int X = 1; X <= M; X++) { memcpy(all[k], PA_[X], 44); all[k][11] = X; k++; memcpy(all[k], PB_[X], 44); all[k][11] = 256 + X; k++; }
    for (int i = 1; i < 510; i++) { int tmp[12]; memcpy(tmp, all[i], 48); int j = i; while (j > 0 && memcmp(all[j-1], tmp, 44) > 0) { memcpy(all[j], all[j-1], 48); j--; } memcpy(all[j], tmp, 48); }
    int rank = 0, ha[512] = {0}, hb[512] = {0};
    for (int i = 0; i < 510; i++) { if (i && memcmp(all[i-1], all[i], 44)) rank++; int id = all[i][11]; if (id < 256) { ca[id] = rank; ha[rank]++; } else { cb[id - 256] = rank; hb[rank]++; } }
    nodes = 0; found = 0;
    if (memcmp(ha, hb, sizeof ha)) { nodes = 1; return 0; }   /* profile histograms differ: not isomorphic */
    prep_twins(); search(ca, cb, 0); return found;
}
int main(int argc, char **argv) {
    recB *R = NULL; long n = 0; int ctl = getenv("TS_CTL") != NULL;  /* control mode: no S-level merging */
    for (int a = 3; a < argc; a++) { FILE *f = fopen(argv[a], "rb"); fseek(f, 0, SEEK_END); long k = ftell(f) / sizeof(recB); rewind(f); R = realloc(R, (n + k) * sizeof(recB)); if (fread(R + n, sizeof(recB), k, f) != (size_t)k) return 1; fclose(f); n += k; }
    qsort(R, n, sizeof(recB), cmpB);
    long groups = 0, ing = 0, maxg = 0, distinct = 0; want = malloc(n * sizeof(uint32_t)); nwant = 0;
    for (long i = 0; i < n; ) { long j = i; while (j < n && R[j].a == R[i].a && R[j].b == R[i].b) j++; distinct++; if (j - i > 1) { groups++; ing += j - i; if (j - i > maxg) maxg = j - i; for (long k = i; k < j; k++) want[nwant++] = R[k].nr; } i = j; }
    printf("B8 objects=%ld distinct=%ld groups=%ld in_groups=%ld max_group=%ld\n", n, distinct, groups, ing, maxg); fflush(stdout);
    qsort(want, nwant, 4, cmp32); { long w = 0; for (long i = 0; i < nwant; i++) if (!w || want[w-1] != want[i]) want[w++] = want[i]; nwant = w; }
    wtab = malloc(nwant * 64); load_wanted(argv[1], argv[2]);
    long sd = 0, sother = 0, pairs = 0, iso = 0, maxnodes = 0, totnodes = 0;
    for (long i = 0; i < n; ) { long j = i; while (j < n && R[j].a == R[i].a && R[j].b == R[i].b) j++;
        long g = j - i;
        if (g > 1) {
            int (*t)[8][8] = malloc(g * sizeof(*t)); int *rep = malloc(g * sizeof(int));
            for (long k = 0; k < g; k++) { tableof(R[i+k].nr, R[i+k].tr, t[k]); rep[k] = k; }
            for (long a = 0; a < g; a++) if (rep[a] == a && !ctl) for (long b = a + 1; b < g; b++) if (rep[b] == b && siso(t[a], t[b])) { rep[b] = a; if (R[i+a].nr == R[i+b].nr) sd++; else { sother++; printf("S-ISO different entries %u %u\n", R[i+a].nr, R[i+b].nr); } }
            for (long a = 0; a < g; a++) if (rep[a] == a) for (long b = a + 1; b < g; b++) if (rep[b] == b) {
                pairs++; powertab(t[a], A); powertab(t[b], B);
                int r = P_iso(); if (nodes > maxnodes) maxnodes = nodes; totnodes += nodes;
                if (pairs % 50 == 0) fprintf(stderr, "P-pairs %ld, nodes total %ld, max %ld, pruned %ld\n", pairs, totnodes, maxnodes, pruned);
                if (r) { iso++; printf("ISOMORPHIC P with S !~= T: %u:%u %u:%u -- POTENTIAL COUNTEREXAMPLE\n", R[i+a].nr, R[i+a].tr, R[i+b].nr, R[i+b].tr); }
                fflush(stdout);
            }
            free(t); free(rep);
        }
        i = j; }
    printf("RESULT B8 objects=%ld self-dual_pairs=%ld other_S-iso=%ld P-pairs_decided=%ld isomorphic_P=%ld max_search_nodes=%ld iso_classes=%ld (expected 22507624)\n", n, sd, sother, pairs, iso, maxnodes, n - sd);
    return iso ? 3 : 0;
}
