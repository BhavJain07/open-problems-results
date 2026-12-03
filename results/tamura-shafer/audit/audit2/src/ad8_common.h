/* ad8_common.h -- AUDIT2 independent order-8 helpers (written for this audit; shares no code with ord8/).
 * Decoder: GAP RecoverMultiplicationTableNC, size 8, nr <= 11433106 (gap/small.gi):
 *   flatmat[1] := 1;
 *   for i in [1..7]: for k in [1..8]: flatmat[1 + k + 9(i-1)] := INT_CHAR(data[k + 8(i-1)][nr]) - 47;
 *                    flatmat[1 + 9 i] := diag[i+1];
 *   mat[r][c] = flatmat[(r-1)*8 + c]   (values 1..8)
 * data = lines of 8diag<diag>.gl after removing the first (copyright) line.
 * Here a file is read whole with zlib, split on '\n'. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <zlib.h>

typedef struct { char diag[9]; long start, end; } idx_t;
static idx_t IDX[400]; static int NIDX;
static void read_idx(const char *path) {
    FILE *f = fopen(path, "r"); if (!f) { perror(path); exit(1); }
    while (NIDX < 400 && fscanf(f, "%8s %ld %ld", IDX[NIDX].diag, &IDX[NIDX].start, &IDX[NIDX].end) == 3) NIDX++;
    fclose(f);
}
/* load file fi; returns pointers to 56 data lines (each of length cnt) */
static char *FBUF; static char *DL[57]; static long DCNT;
static void load_file(const char *dir, int fi) {
    char path[2048]; snprintf(path, sizeof path, "%s/8diag%s.gl.gz", dir, IDX[fi].diag);
    gzFile g = gzopen(path, "rb"); if (!g) { perror(path); exit(1); }
    size_t cap = 1 << 20, len = 0; free(FBUF); FBUF = malloc(cap);
    for (;;) { if (len + (1 << 16) > cap) { cap *= 2; FBUF = realloc(FBUF, cap); } int r = gzread(g, FBUF + len, 1 << 16); if (r <= 0) break; len += r; }
    gzclose(g);
    /* split lines */
    char *lines[64]; int nl = 0; char *p = FBUF, *e = FBUF + len;
    while (p < e && nl < 64) { char *q = memchr(p, '\n', e - p); if (!q) q = e; *q = 0; lines[nl++] = p; p = q + 1; }
    while (nl > 0 && strlen(lines[nl-1]) == 0) nl--;
    if (nl != 57 || lines[0][0] != '#') { fprintf(stderr, "bad file %s: %d lines\n", path, nl); exit(1); }
    long cnt = IDX[fi].end - IDX[fi].start;
    for (int l = 1; l <= 56; l++) { DL[l] = lines[l]; long ll = strlen(lines[l]); if (ll && lines[l][ll-1] == '\r') lines[l][--ll] = 0; if (ll != cnt) { fprintf(stderr, "len %s line %d: %ld vs %ld\n", path, l, ll, cnt); exit(1); } }
    DCNT = cnt;
}
/* decode entry nr (1-based within file) into t[r][c], 0-based values */
static void decode(int fi, long nr, uint8_t t[8][8]) {
    int flat[65]; flat[1] = 1;
    const char *dg = IDX[fi].diag;
    for (int i = 1; i <= 7; i++) {
        for (int k = 1; k <= 8; k++) flat[1 + k + 9*(i-1)] = (int)(unsigned char)DL[k + 8*(i-1)][nr-1] - 47;
        flat[1 + 9*i] = dg[i] - '0';   /* diag[i+1], 1-based */
    }
    for (int r = 1; r <= 8; r++) for (int c = 1; c <= 8; c++) t[r-1][c-1] = (uint8_t)(flat[(r-1)*8 + c] - 1);
}
/* ---------- canonical form of an 8-element magma (exact) ----------
 * Equivariant colour refinement (signatures sorted exactly, colours = rank of signature), then the
 * lexicographically least relabelled table (row-major) over all bijections that send colour class k
 * onto a fixed block of positions (blocks ordered by colour rank).  Equal forms <=> isomorphic.  */
typedef struct { uint8_t v[64]; } cf_t;
static int cmpi(const void *a, const void *b) { return *(const int*)a - *(const int*)b; }
static void refine8(const uint8_t t[8][8], int col[8]) {
    /* initial colour: idempotent */
    for (int x = 0; x < 8; x++) col[x] = t[x][x] == x;
    int ncol = -1;
    for (int it = 0; it < 20; it++) {
        int sig[8][1 + 8 + 1]; /* col, sorted triples encoded, col of x*x */
        for (int x = 0; x < 8; x++) {
            int tr[8]; for (int y = 0; y < 8; y++) tr[y] = col[y] * 4096 + col[t[x][y]] * 64 + col[t[y][x]];
            qsort(tr, 8, sizeof(int), cmpi);
            sig[x][0] = col[x]; memcpy(&sig[x][1], tr, sizeof tr); sig[x][9] = col[t[x][x]];
        }
        /* rank signatures */
        int ord[8]; for (int i = 0; i < 8; i++) ord[i] = i;
        for (int i = 1; i < 8; i++) { int v = ord[i], j = i; while (j > 0 && memcmp(sig[ord[j-1]], sig[v], sizeof sig[0]) > 0) { ord[j] = ord[j-1]; j--; } ord[j] = v; }
        int nc[8], r = 0; for (int i = 0; i < 8; i++) { if (i && memcmp(sig[ord[i-1]], sig[ord[i]], sizeof sig[0])) r++; nc[ord[i]] = r; }
        /* memcmp on int arrays is a fixed total order on contents -> ranks equivariant */
        memcpy(col, nc, sizeof nc);
        if (r + 1 == ncol) break; ncol = r + 1;
    }
}
static uint8_t CT[8][8]; static int CPOS[8]; static int CBLK_ELEMS[8][8], CBLK_N[8], CBLK_START[8], CNB;
static cf_t CBEST; static int CHAVE; static long CPERMS;
static int CUSED[8];
static void crec(int b, int i) {
    if (b == CNB) {
        CPERMS++;
        /* build relabelled table, compare row-major */
        uint8_t v[64]; int inv[8]; for (int x = 0; x < 8; x++) inv[CPOS[x]] = x;
        for (int p = 0; p < 8; p++) for (int q = 0; q < 8; q++) v[p*8+q] = (uint8_t)CPOS[CT[inv[p]][inv[q]]];
        if (!CHAVE || memcmp(v, CBEST.v, 64) < 0) { memcpy(CBEST.v, v, 64); CHAVE = 1; }
        return;
    }
    if (i == CBLK_N[b]) { crec(b + 1, 0); return; }
    for (int k = 0; k < CBLK_N[b]; k++) { int x = CBLK_ELEMS[b][k]; if (CUSED[x]) continue; CUSED[x] = 1; CPOS[x] = CBLK_START[b] + i; crec(b, i + 1); CUSED[x] = 0; }
}
static cf_t canon8(const uint8_t t[8][8]) {
    int col[8]; refine8(t, col);
    memcpy(CT, t, 64);
    int maxc = 0; for (int x = 0; x < 8; x++) if (col[x] > maxc) maxc = col[x];
    CNB = maxc + 1; int s = 0;
    for (int c = 0; c <= maxc; c++) { CBLK_N[c] = 0; CBLK_START[c] = s; for (int x = 0; x < 8; x++) if (col[x] == c) CBLK_ELEMS[c][CBLK_N[c]++] = x; s += CBLK_N[c]; }
    CHAVE = 0; memset(CUSED, 0, sizeof CUSED); crec(0, 0);
    return CBEST;
}
/* brute force canonical form over all 8! bijections (row-major lexicographic min) */
static cf_t canon8_brute(const uint8_t t[8][8]) {
    int p[8] = {0,1,2,3,4,5,6,7}; cf_t best; int have = 0;
    /* iterate permutations in lexicographic order */
    for (;;) {
        uint8_t v[64]; int inv[8]; for (int x = 0; x < 8; x++) inv[p[x]] = x;
        int better = !have, decided = !have;
        for (int a = 0; a < 64 && !decided; a++) { int pp = a >> 3, qq = a & 7; uint8_t w = (uint8_t)p[t[inv[pp]][inv[qq]]]; v[a] = w; if (w != best.v[a]) { better = w < best.v[a]; decided = 1; } }
        if (better) { for (int a = 0; a < 64; a++) { int pp = a >> 3, qq = a & 7; best.v[a] = (uint8_t)p[t[inv[pp]][inv[qq]]]; } have = 1; }
        int i = 6; while (i >= 0 && p[i] > p[i+1]) i--; if (i < 0) break;
        int j = 7; while (p[j] < p[i]) j--; int tmp = p[i]; p[i] = p[j]; p[j] = tmp;
        for (int a = i + 1, b = 7; a < b; a++, b--) { tmp = p[a]; p[a] = p[b]; p[b] = tmp; }
    }
    return best;
}
static void transpose8(const uint8_t a[8][8], uint8_t b[8][8]) { for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) b[x][y] = a[y][x]; }
static void pack24(const cf_t *c, uint8_t out[24]) { memset(out, 0, 24); for (int i = 0; i < 64; i++) { int bit = 3*i; uint32_t v = c->v[i]; out[bit >> 3] |= (uint8_t)(v << (bit & 7)); if ((bit & 7) > 5) out[(bit >> 3) + 1] |= (uint8_t)(v >> (8 - (bit & 7))); } }
