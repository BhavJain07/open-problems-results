/* a8_exact.c -- Program A8, pass 2/3.
 * Reads all pass-1 record files, sorts by invariant, forms groups of equal invariant, and decides every
 * group exactly:
 *  (1) S-level: members whose 8-element semigroups are isomorphic are merged (this is how the self-dual
 *      pairs (S, S^op) are found; any other S-level isomorphism would contradict Smallsemi irredundancy
 *      and is reported).
 *  (2) P-level, for every pair of S-level classes in the group: exact joint colour refinement of
 *      P(S) and P(T) (signatures: colour, sorted multiset of (c(Y),c(XY),c(YX)), sorted multiset of
 *      (c(Y),c(Z)) over YZ = X); if the colour histograms ever differ, P(S) !~= P(T) (exact, no hashing).
 *  (3) Otherwise: nauty 2.8.9 canonical form of the E/L/R/O/Q graph of the Cayley table (as in
 *      scripts/ts_exact.c); equal canonical graphs <=> P(S) ~= P(T) => POTENTIAL COUNTEREXAMPLE.
 * Usage: a8_exact <datadir> <diag_index> <groups_out.txt> rec1.bin rec2.bin ... */
#define MAXN 0
#include "nauty.h"
#include "nausparse.h"
#include "dec8.h"
typedef struct { uint64_t hi, lo; uint32_t g; uint8_t op, pad[3]; } rec_t;
static int cmprec(const void *a, const void *b) { const rec_t *x = a, *y = b;
    if (x->hi != y->hi) return x->hi < y->hi ? -1 : 1; if (x->lo != y->lo) return x->lo < y->lo ? -1 : 1;
    if (x->g != y->g) return x->g < y->g ? -1 : 1; return (int)x->op - (int)y->op; }
/* --- tables of needed semigroups --- */
static uint32_t *need; static long nneed; static uint8_t *tabs;
static int cmpu32(const void *a, const void *b) { uint32_t x = *(const uint32_t*)a, y = *(const uint32_t*)b; return (x > y) - (x < y); }
static long findneed(uint32_t g) { long lo = 0, hi = nneed - 1; while (lo <= hi) { long m = (lo + hi) / 2; if (need[m] == g) return m; if (need[m] < g) lo = m + 1; else hi = m - 1; } return -1; }
static void cbtab(long g, const uint8_t *t) { long i = findneed((uint32_t)g); if (i >= 0) memcpy(tabs + 64*i, t, 64); }
static void get_table(uint32_t g, int op, uint8_t T[64]) { const uint8_t *t = tabs + 64*findneed(g); for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) T[x*8+y] = op ? t[y*8+x] : t[x*8+y]; }
/* --- S-level isomorphism (8 elements) --- */
static const uint8_t *SA, *SB; static int smp[8], sused[8];
static int sbt(int i) {
    if (i == 8) { for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) if (smp[SA[x*8+y]] != SB[smp[x]*8+smp[y]]) return 0; return 1; }
    for (int v = 0; v < 8; v++) if (!sused[v]) {
        smp[i] = v; int ok = (SA[i*8+i] <= i) ? smp[SA[i*8+i]] == SB[v*8+v] : 1;
        for (int j = 0; j < i && ok; j++) { int a = SA[i*8+j], b = SA[j*8+i]; if (a <= i && smp[a] != SB[v*8+smp[j]]) ok = 0; if (b <= i && smp[b] != SB[smp[j]*8+v]) ok = 0; }
        if (ok) { sused[v] = 1; if (sbt(i+1)) { sused[v] = 0; return 1; } sused[v] = 0; }
    }
    return 0;
}
static int s_iso(const uint8_t *A, const uint8_t *B) { SA = A; SB = B; memset(sused, 0, sizeof sused); return sbt(0); }
/* --- P(S) --- */
static void build_P(const uint8_t *T, uint8_t P[256][256]) {
    uint8_t lx[8][256];
    for (int x = 0; x < 8; x++) { lx[x][0] = 0; for (int m = 1; m < 256; m++) lx[x][m] = lx[x][m & (m-1)] | (uint8_t)(1u << T[x*8 + __builtin_ctz(m)]); }
    for (int Y = 0; Y < 256; Y++) P[0][Y] = 0;
    for (int X = 1; X < 256; X++) for (int Y = 0; Y < 256; Y++) P[X][Y] = P[X & (X-1)][Y] | lx[__builtin_ctz(X)][Y];
}
/* --- exact joint colour refinement on two magmas of 255 elements (indices 1..255) --- */
static uint8_t PA[256][256], PB[256][256];
static int colA[256], colB[256];
typedef struct { int mag, x; } item_t;
static uint64_t *sigs[512]; static int siglen[512];
static int cmpu64(const void *a, const void *b) { uint64_t x = *(const uint64_t*)a, y = *(const uint64_t*)b; return (x > y) - (x < y); }
static int cmpitem(const void *a, const void *b) { int i = *(const int*)a, j = *(const int*)b;
    if (siglen[i] != siglen[j]) return siglen[i] - siglen[j];
    for (int k = 0; k < siglen[i]; k++) if (sigs[i][k] != sigs[j][k]) return sigs[i][k] < sigs[j][k] ? -1 : 1; return 0; }
static void mksig(uint8_t P[256][256], int *col, int base) {
    static int pc[256]; static uint64_t *pre[256]; static int init = 0;
    if (!init) { for (int i = 0; i < 256; i++) pre[i] = malloc(sizeof(uint64_t)*65536); for (int i = 0; i < 512; i++) sigs[i] = malloc(sizeof(uint64_t)*(1 + 255 + 1 + 65536)); init = 1; }
    for (int X = 1; X < 256; X++) pc[X] = 0;
    for (int Y = 1; Y < 256; Y++) for (int Z = 1; Z < 256; Z++) { int X = P[Y][Z]; pre[X][pc[X]++] = (uint64_t)col[Y] << 20 | col[Z]; }
    for (int X = 1; X < 256; X++) {
        uint64_t *s = sigs[base + X]; int k = 0; s[k++] = col[X];
        uint64_t t[255]; for (int Y = 1; Y < 256; Y++) t[Y-1] = (uint64_t)col[Y] << 40 | (uint64_t)col[P[X][Y]] << 20 | col[P[Y][X]];
        qsort(t, 255, sizeof(uint64_t), cmpu64); memcpy(s + k, t, sizeof t); k += 255;
        s[k++] = 0xffffffffffffffffULL; qsort(pre[X], pc[X], sizeof(uint64_t), cmpu64); memcpy(s + k, pre[X], sizeof(uint64_t)*pc[X]); k += pc[X];
        siglen[base + X] = k;
    }
}
/* returns 1 if refinement proves non-isomorphic, 0 if stable with equal histograms */
static int wl_distinguish(void) {
    for (int X = 0; X < 256; X++) colA[X] = colB[X] = 0;
    int ncol = 1;
    for (int round = 0; round < 300; round++) {
        mksig(PA, colA, 0); mksig(PB, colB, 256);
        int ord[510], k = 0; for (int X = 1; X < 256; X++) { ord[k++] = X; ord[k++] = 256 + X; }
        qsort(ord, 510, sizeof(int), cmpitem);
        int nc = 0, newc[512]; for (int i = 0; i < 510; i++) { if (i && cmpitem(&ord[i-1], &ord[i])) nc++; newc[ord[i]] = nc; } nc++;
        int hA[512] = {0}, hB[512] = {0};
        for (int X = 1; X < 256; X++) { colA[X] = newc[X]; colB[X] = newc[256+X]; hA[colA[X]]++; hB[colB[X]]++; }
        if (memcmp(hA, hB, sizeof hA)) return 1;
        if (nc == ncol) return 0; ncol = nc;
    }
    return 0;
}
/* --- nauty canonical form of the magma graph --- */
/* canonical form of the magma graph with an initial ordered partition given by an isomorphism-invariant
 * element colouring col[] (the joint stable colouring from wl_distinguish, whose colour values are
 * comparable between the two magmas). E/L/R/O vertices of element x go to the cell of col[x] inside their
 * block; cells ordered by colour value.  If P(S) ~= P(T) then some isomorphism preserves col (col is
 * canonical), so canonical forms of (G_S, pi_S) and (G_T, pi_T) coincide; conversely equal canonical forms
 * give a colour-preserving graph isomorphism, hence a magma isomorphism. */
static void canon_col(uint8_t P[256][256], const int *col, sparsegraph *cg);
static void canon(uint8_t P[256][256], sparsegraph *cg) {
    int m = 255, nv = 4*m + m*m; size_t ne = 2*(3*(size_t)m + 3*(size_t)m*m);
    SG_DECL(g); SG_ALLOC(g, nv, ne, "alloc"); g.nv = nv; g.nde = ne;
    int *deg = calloc(nv, sizeof(int));
    #define Ev(x) (x)
    #define Lv(x) (m + (x))
    #define Rv(x) (2*m + (x))
    #define Ov(x) (3*m + (x))
    #define Qv(x,y) (4*m + (x)*m + (y))
    for (int x = 0; x < m; x++) { deg[Ev(x)] = 3; deg[Lv(x)] = 1 + m; deg[Rv(x)] = 1 + m; deg[Ov(x)] = 1; }
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) { deg[Qv(x,y)] = 3; deg[Ov(P[x+1][y+1]-1)]++; }
    size_t pos = 0; for (int v = 0; v < nv; v++) { g.v[v] = pos; g.d[v] = 0; pos += deg[v]; }
    #define ADDE(a,b) do { g.e[g.v[a] + g.d[a]++] = (b); g.e[g.v[b] + g.d[b]++] = (a); } while (0)
    for (int x = 0; x < m; x++) { ADDE(Ev(x), Lv(x)); ADDE(Ev(x), Rv(x)); ADDE(Ev(x), Ov(x)); }
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) { ADDE(Qv(x,y), Lv(x)); ADDE(Qv(x,y), Rv(y)); ADDE(Qv(x,y), Ov(P[x+1][y+1]-1)); }
    free(deg);
    int *lab = malloc(nv*sizeof(int)), *ptn = malloc(nv*sizeof(int)), *orb = malloc(nv*sizeof(int));
    for (int v = 0; v < nv; v++) { lab[v] = v; ptn[v] = 1; }
    ptn[m-1] = ptn[2*m-1] = ptn[3*m-1] = ptn[4*m-1] = ptn[nv-1] = 0;
    DEFAULTOPTIONS_SPARSEGRAPH(opt); opt.getcanon = TRUE; opt.defaultptn = FALSE; statsblk st;
    sparsenauty(&g, lab, ptn, orb, &opt, &st, cg); sortlists_sg(cg);
    free(lab); free(ptn); free(orb); SG_FREE(g);
}
static void canon_col(uint8_t P[256][256], const int *col, sparsegraph *cg) {
    int m = 255, nv = 4*m + m*m; size_t ne = 2*(3*(size_t)m + 3*(size_t)m*m);
    SG_DECL(g); SG_ALLOC(g, nv, ne, "alloc"); g.nv = nv; g.nde = ne;
    int *deg = calloc(nv, sizeof(int));
    for (int x = 0; x < m; x++) { deg[x] = 3; deg[m+x] = 1 + m; deg[2*m+x] = 1 + m; deg[3*m+x] = 1; }
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) { deg[4*m + x*m + y] = 3; deg[3*m + P[x+1][y+1]-1]++; }
    size_t pos = 0; for (int v = 0; v < nv; v++) { g.v[v] = pos; g.d[v] = 0; pos += deg[v]; }
    for (int x = 0; x < m; x++) { ADDE(x, m+x); ADDE(x, 2*m+x); ADDE(x, 3*m+x); }
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) { int q = 4*m + x*m + y; ADDE(q, m+x); ADDE(q, 2*m+y); ADDE(q, 3*m + P[x+1][y+1]-1); }
    free(deg);
    int *lab = malloc(nv*sizeof(int)), *ptn = malloc(nv*sizeof(int)), *orb = malloc(nv*sizeof(int));
    int ord[255]; for (int i = 0; i < m; i++) ord[i] = i;
    for (int i = 1; i < m; i++) { int v = ord[i], j = i; while (j > 0 && col[ord[j-1]+1] > col[v+1]) { ord[j] = ord[j-1]; j--; } ord[j] = v; }
    int k = 0;
    for (int blk = 0; blk < 4; blk++) for (int i = 0; i < m; i++) { lab[k] = blk*m + ord[i]; ptn[k] = (i == m-1 || col[ord[i]+1] != col[ord[i+1]+1]) ? 0 : 1; k++; }
    for (int v = 4*m; v < nv; v++) { lab[k] = v; ptn[k++] = 1; } ptn[nv-1] = 0;
    DEFAULTOPTIONS_SPARSEGRAPH(opt); opt.getcanon = TRUE; opt.defaultptn = FALSE; statsblk st;
    sparsenauty(&g, lab, ptn, orb, &opt, &st, cg); sortlists_sg(cg);
    free(lab); free(ptn); free(orb); SG_FREE(g);
}
int main(int argc, char **argv) {
    long cap = 0, nrec = 0; rec_t *R = NULL; int ctl = getenv("TS_CTL") != NULL;  /* control mode: no S-level merging */
    for (int a = 4; a < argc; a++) { FILE *f = fopen(argv[a], "rb"); fseek(f, 0, SEEK_END); long n = ftell(f) / sizeof(rec_t); rewind(f);
        R = realloc(R, (nrec + n) * sizeof(rec_t)); if (fread(R + nrec, sizeof(rec_t), n, f) != (size_t)n) return 1; fclose(f); nrec += n; }
    (void)cap;
    qsort(R, nrec, sizeof(rec_t), cmprec);
    /* groups */
    FILE *go = fopen(argv[3], "w"); long ngroups = 0, ingroups = 0, maxg = 0;
    need = malloc(sizeof(uint32_t) * nrec); nneed = 0;
    for (long i = 0; i < nrec; ) { long j = i; while (j < nrec && R[j].hi == R[i].hi && R[j].lo == R[i].lo) j++;
        if (j - i > 1) { ngroups++; ingroups += j - i; if (j - i > maxg) maxg = j - i; fprintf(go, "%016llx%016llx %ld", (unsigned long long)R[i].hi, (unsigned long long)R[i].lo, j - i);
            for (long k = i; k < j; k++) { fprintf(go, " %u:%u", R[k].g, R[k].op); need[nneed++] = R[k].g; } fprintf(go, "\n"); }
        i = j; }
    fclose(go);
    long distinct = 0; for (long i = 0; i < nrec; ) { long j = i; while (j < nrec && R[j].hi == R[i].hi && R[j].lo == R[i].lo) j++; distinct++; i = j; }
    printf("objects=%ld distinct_invariants=%ld groups=%ld objects_in_groups=%ld max_group=%ld\n", nrec, distinct, ngroups, ingroups, maxg); fflush(stdout);
    qsort(need, nneed, sizeof(uint32_t), cmpu32); { long w = 0; for (long i = 0; i < nneed; i++) if (!w || need[w-1] != need[i]) need[w++] = need[i]; nneed = w; }
    tabs = calloc(nneed, 64); dec8_run(argv[1], argv[2], 0, 100000, cbtab);
    /* decide groups */
    long skipP = getenv("SKIP_P_GROUPS") ? atol(getenv("SKIP_P_GROUPS")) : 0, prevP = 0;
    long donegroups = 0, sdpairs = 0, sother = 0, wlsep = 0, nautysep = 0, isoP = 0, pairsP = 0;
    for (long i = 0; i < nrec; ) { long j = i; while (j < nrec && R[j].hi == R[i].hi && R[j].lo == R[i].lo) j++;
        long gsz = j - i;
        if (gsz > 1) {
            uint8_t (*Ts)[64] = malloc(gsz * 64); int *cls = malloc(gsz * sizeof(int));
            for (long k = 0; k < gsz; k++) { get_table(R[i+k].g, R[i+k].op, Ts[k]); cls[k] = k; }
            for (long a = 0; a < gsz; a++) if (cls[a] == a && !ctl) for (long b = a+1; b < gsz; b++) if (cls[b] == b && s_iso(Ts[a], Ts[b])) {
                cls[b] = a; if (R[i+a].g == R[i+b].g) sdpairs++; else { sother++; printf("S-LEVEL ISO between different library entries %u:%u %u:%u\n", R[i+a].g, R[i+a].op, R[i+b].g, R[i+b].op); } }
            for (long a = 0; a < gsz; a++) if (cls[a] == a) for (long b = a+1; b < gsz; b++) if (cls[b] == b) {
                pairsP++;
                if (donegroups < skipP) { prevP++; continue; }   /* decided in an earlier (logged) run */
                build_P(Ts[a], PA); build_P(Ts[b], PB);
                if (wl_distinguish()) { wlsep++; continue; }
                sparsegraph c1, c2; SG_INIT(c1); SG_INIT(c2); canon_col(PA, colA, &c1); canon_col(PB, colB, &c2);
                if (aresame_sg(&c1, &c2)) { isoP++; printf("ISOMORPHIC P(S), P(T) with S !~= T: %u:%u %u:%u -- POTENTIAL COUNTEREXAMPLE\n", R[i+a].g, R[i+a].op, R[i+b].g, R[i+b].op); }
                else { nautysep++; printf("nauty-separated %u:%u %u:%u\n", R[i+a].g, R[i+a].op, R[i+b].g, R[i+b].op); }
                SG_FREE(c1); SG_FREE(c2); fflush(stdout);
            }
            free(Ts); free(cls);
            if (++donegroups % 20000 == 0) { fprintf(stderr, "groups done %ld / %ld, P-pairs %ld\n", donegroups, ngroups, pairsP); }
        }
        i = j; }
    printf("RESULT objects=%ld self-dual_pairs=%ld other_S-iso=%ld P-pairs_to_decide=%ld WL-separated=%ld nauty-separated=%ld ISOMORPHIC_P=%ld\n",
           nrec, sdpairs, sother, pairsP, wlsep, nautysep, isoP);
    printf("P-pairs in the first %ld groups taken from the earlier run: %ld\n", skipP, prevP);
    printf("iso classes = objects - self-dual pairs = %ld (expected 22507624)\n", nrec - sdpairs);
    return isoP ? 3 : 0;
}
