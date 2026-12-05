/* aud3.c -- independent referee code for round3/NOTES.md (written from scratch; shares no code with round3/src).
 * Modes:
 *   aud3 cov  n dir            : library (au_n{n}.tables + opposites): counts 3-nil, Thm6 (mono), Cor5 (no split),
 *                                 Criterion C (own S1-S3), by stratum (a,|N|,s)
 *   aud3 lem  n dir            : Lemma 1(a),(b) counting identities for every X, every 3-nil S
 *   aud3 aut  n dir [step] [only-file] : Aut(P(S)) via nauty (own graph encoding); checks Prop2, Thm3, Thm4, S1-S3 on orbits
 *   aud3 rand n a s count seed : random labelled tables; labelled fractions AND |stab|-reweighted (class-uniform) fractions
 */
#define MAXN 0
#include "nauty.h"
#include "nausparse.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static int n, Q, z, Nm, Am;
static uint8_t T[8][8];
static uint16_t P[256][256];          /* P[X][Y], X,Y in 1..Q (bitmasks) */
static uint16_t PB[256][256];         /* product in P(S-bar) */
static int Zm;                         /* bitmask {z} */
static int nK, Kmask[8], Ksplit[8], nonsplitA;
static int twinOf[8];                  /* S-twin class mask of element */

static void buildP(uint16_t PP[256][256], uint8_t TT[8][8]) {
    for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) {
        int r = 0;
        for (int x = 0; x < n; x++) if (X >> x & 1) for (int y = 0; y < n; y++) if (Y >> y & 1) r |= 1 << TT[x][y];
        PP[X][Y] = r;
    }
}
static int is3nil(void) {
    int c = T[T[0][0]][0];
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) for (int w = 0; w < n; w++) {
        if (T[T[x][y]][w] != c) return 0; if (T[x][T[y][w]] != c) return 0; }
    return 1;
}
static void structure(void) {
    z = T[T[0][0]][0]; Zm = 1 << z; Nm = 0;
    for (int x = 0; x < n; x++) { int ann = 1; for (int y = 0; y < n; y++) if (T[x][y] != z || T[y][x] != z) ann = 0; if (ann) Nm |= 1 << x; }
    Am = ((1 << n) - 1) & ~Nm;
    /* twins */
    for (int a = 0; a < n; a++) { twinOf[a] = 0; for (int b = 0; b < n; b++) { int same = 1; for (int y = 0; y < n; y++) if (T[a][y] != T[b][y] || T[y][a] != T[y][b]) same = 0; if (same) twinOf[a] |= 1 << b; } }
    /* support classes: signature = (row zero pattern, column zero pattern) */
    nK = 0; int done = 0; nonsplitA = 0;
    for (int a = 0; a < n; a++) if ((Am >> a & 1) && !(done >> a & 1)) {
        int ra = 0, ca = 0; for (int y = 0; y < n; y++) { if (T[a][y] != z) ra |= 1 << y; if (T[y][a] != z) ca |= 1 << y; }
        int K = 0;
        for (int b = 0; b < n; b++) if (Am >> b & 1) { int rb = 0, cb = 0; for (int y = 0; y < n; y++) { if (T[b][y] != z) rb |= 1 << y; if (T[y][b] != z) cb |= 1 << y; } if (ra == rb && ca == cb) K |= 1 << b; }
        done |= K; Kmask[nK] = K;
        /* split iff K is not a single twin class */
        Ksplit[nK] = (twinOf[a] & Am) != K;   /* twinOf[a] subset of K automatically */
        if (!Ksplit[nK]) nonsplitA |= K;
        nK++;
    }
}
static int mono(void) {
    for (int x = 0; x < n; x++) { int v = -1; for (int y = 0; y < n; y++) if (T[x][y] != z) { if (v >= 0 && v != T[x][y]) return 0; v = T[x][y]; } }
    for (int y = 0; y < n; y++) { int v = -1; for (int x = 0; x < n; x++) if (T[x][y] != z) { if (v >= 0 && v != T[x][y]) return 0; v = T[x][y]; } }
    return 1;
}
static int anysplit(void) { for (int i = 0; i < nK; i++) if (Ksplit[i]) return 1; return 0; }
static int isMersenne(long v) { return ((v + 1) & v) == 0; }   /* v = 2^k - 1, k >= 0 */

/* ---------- own S1-S3 ---------- */
static int qtwin_size(int U) {   /* size of the Q-twin class of U, over ALL of Q (full rows/cols) */
    int c = 0;
    for (int X = 1; X <= Q; X++) { int ok = 1; for (int Y = 1; Y <= Q && ok; Y++) if (P[X][Y] != P[U][Y] || P[Y][X] != P[Y][U]) ok = 0; c += ok; }
    return c;
}
static int qtwin_inside(int U, int K) { /* every Q-twin of U lies inside K ? (Thm 4 part 3) */
    for (int X = 1; X <= Q; X++) { int ok = 1; for (int Y = 1; Y <= Q && ok; Y++) if (P[X][Y] != P[U][Y] || P[Y][X] != P[Y][U]) ok = 0; if (ok && (X & ~K)) return 0; }
    return 1;
}
/* singleton form via enumeration of all compositions c_1<=...<=c_m, sum n */
static int gen_ok; static int fsorted[64], flen;
static int cmpint(const void *a, const void *b) { return *(int*)a - *(int*)b; }
static void tryc(int *c, int m) {
    int g[64], k = 0;
    for (int J = 1; J < (1 << m); J++) { long p = 1; for (int i = 0; i < m; i++) if (J >> i & 1) p *= (1L << c[i]) - 1; g[k++] = (int)p; }
    qsort(g, k, sizeof(int), cmpint);
    if (k == flen && !memcmp(g, fsorted, k * sizeof(int))) gen_ok = 1;
}
static void comp(int *c, int i, int m, int rem, int minv) {
    if (gen_ok) return;
    if (i == m) { if (rem == 0) tryc(c, m); return; }
    for (int v = minv; v <= rem; v++) { c[i] = v; comp(c, i + 1, m, rem - v, v); }
}
static int singleton_form(int *f, int len) {
    int m = 0; while ((1 << m) - 1 < len) m++;
    if ((1 << m) - 1 != len) return 0;
    if (m > __builtin_popcount(Nm)) return 0;
    memcpy(fsorted, f, len * sizeof(int)); qsort(fsorted, len, sizeof(int), cmpint); flen = len;
    gen_ok = 0; int c[16]; comp(c, 0, m, n, 1); return gen_ok;
}
static int S2(int U) {
    int cl[512] = {0}, cr[512] = {0};
    for (int Y = 1; Y <= Q; Y++) { cl[P[U][Y]]++; cr[P[Y][U]]++; }
    int fl[300], fr[300], kl = 0, kr = 0;
    for (int C = 1; C < 512; C++) { if (cl[C]) fl[kl++] = cl[C]; if (cr[C]) fr[kr++] = cr[C]; }
    if (kl > 63 || kr > 63) return 0;
    return singleton_form(fl, kl) && singleton_form(fr, kr);
}
static signed char colMers[512];
static int colour_mersenne(int C) {
    if (colMers[C]) return colMers[C] > 0;
    int ok = 1;
    for (int X = 1; X <= Q && ok; X++) { long a = 0, b = 0; for (int Y = 1; Y <= Q; Y++) { a += P[X][Y] == C; b += P[Y][X] == C; } if (!isMersenne(a) || !isMersenne(b)) ok = 0; }
    colMers[C] = ok ? 1 : -1; return ok;
}
static int S3(int U) {
    for (int y = 0; y < n; y++) if (nonsplitA >> y & 1) {
        int c1 = P[U][1 << y], c2 = P[1 << y][U];
        if (c1 != Zm && !colour_mersenne(c1)) return 0;
        if (c2 != Zm && !colour_mersenne(c2)) return 0;
    }
    return 1;
}
static int S1(int U) { return isMersenne(qtwin_size(U)); }
static int passS(int U) { return S1(U) && S2(U) && S3(U); }
static int in_twin(int U) { int a = __builtin_ctz(U); return (U & ~twinOf[a]) == 0; }
static long critC_fail_U;
static int criterionC(void) {   /* returns 1 if Criterion C certifies */
    memset(colMers, 0, sizeof colMers);
    for (int i = 0; i < nK; i++) if (Ksplit[i]) {
        int K = Kmask[i];
        for (int U = K; U; U = (U - 1) & K) if (!in_twin(U) && passS(U)) { return 0; }
    }
    return 1;
}

/* ---------- library loop ---------- */
static uint8_t *load(const char *p, long *sz) { FILE *f = fopen(p, "rb"); if (!f) { perror(p); exit(1); } fseek(f, 0, SEEK_END); *sz = ftell(f); rewind(f); uint8_t *b = malloc(*sz); if (fread(b, 1, *sz, f) != (size_t)*sz) exit(1); fclose(f); return b; }

/* ---------- nauty automorphisms ---------- */
#define MAXGEN 4096
static int ngen, gen[MAXGEN][256];
static void ua(int count, int *perm, int *orbits, int numorbits, int stabvertex, int nv) {
    if (ngen < MAXGEN) { gen[ngen][0] = 0; for (int X = 1; X <= Q; X++) gen[ngen][X] = perm[X - 1] + 1; ngen++; }
    else { fprintf(stderr, "too many generators\n"); exit(2); }
}
static int eorb[256];
static void autP(void) {
    int m = Q; int npair = 0;
    for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) if (P[X][Y] != Zm) npair++;
    int nv = 3 * m + npair; size_t ne = 2 * (2 * (size_t)m + 3 * (size_t)npair);
    SG_DECL(g); SG_ALLOC(g, nv, ne, "alloc"); g.nv = nv; g.nde = ne;
    int *deg = calloc(nv, sizeof(int));
    /* L_X = X-1, R_X = m+X-1, O_X = 2m+X-1 */
    for (int x = 0; x < m; x++) { deg[x] += 1; deg[m + x] += 2; deg[2 * m + x] += 1; }
    for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) if (P[X][Y] != Zm) { deg[X - 1]++; deg[m + Y - 1]++; deg[2 * m + P[X][Y] - 1]++; }
    int q = 3 * m; for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) if (P[X][Y] != Zm) deg[q++] = 3;
    size_t pos = 0; for (int v = 0; v < nv; v++) { g.v[v] = pos; g.d[v] = 0; pos += deg[v]; }
#define ADD(a,b) do { g.e[g.v[a] + g.d[a]++] = (b); g.e[g.v[b] + g.d[b]++] = (a); } while (0)
    for (int x = 0; x < m; x++) { ADD(x, m + x); ADD(m + x, 2 * m + x); }
    q = 3 * m; for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) if (P[X][Y] != Zm) { ADD(q, X - 1); ADD(q, m + Y - 1); ADD(q, 2 * m + P[X][Y] - 1); q++; }
    int *lab = malloc(nv * sizeof(int)), *ptn = malloc(nv * sizeof(int)), *orb = malloc(nv * sizeof(int));
    int k = 0, zi = Zm - 1;
    for (int c = 0; c < 3; c++) { lab[k] = c * m + zi; ptn[k++] = 0; for (int x = 0; x < m; x++) if (x != zi) { lab[k] = c * m + x; ptn[k++] = 1; } ptn[k - 1] = 0; }
    for (int v = 3 * m; v < nv; v++) { lab[k] = v; ptn[k++] = 1; } if (nv > 3 * m) ptn[k - 1] = 0;
    DEFAULTOPTIONS_SPARSEGRAPH(opt); opt.getcanon = FALSE; opt.defaultptn = FALSE; opt.userautomproc = ua; statsblk st;
    ngen = 0;
    sparsenauty(&g, lab, ptn, orb, &opt, &st, NULL);
    for (int X = 1; X <= Q; X++) eorb[X] = orb[X - 1] + 1;
    free(lab); free(ptn); free(orb); free(deg); SG_FREE(g);
}
static long fails[16]; static const char *fname[16] = {"gen-not-auto","gen-moves-Z","Prop2(z-type change)","Thm3(psibar not auto of P(Sbar))","Thm4.1(P(K) not onto P(K'))","Thm4.2/S1(orbit twin size)","S1-S3 reject orbit elt of {t}","CritC says certified but orbit elt not in twin class","Thm4.3(Q-twin of light U in K leaves K)","Lemma1a","Lemma1b","exotic(sanity count)"};
static int imgset(int *a, int X) { return a[X]; }
static void check_aut(long k, int op) {
    int bad[16] = {0};
    /* S-bar */
    int p0 = -1; for (int x = 0; x < n && p0 < 0; x++) for (int y = 0; y < n; y++) if (T[x][y] != z) { p0 = T[x][y]; break; }
    uint8_t TB[8][8]; for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) TB[x][y] = (T[x][y] == z) ? z : p0;
    buildP(PB, TB);
    autP();
    for (int i = 0; i < ngen; i++) {
        int *a = gen[i];
        for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) if (a[P[X][Y]] != P[a[X]][a[Y]]) { bad[0] = 1; goto nx; }
        nx:
        if (a[Zm] != Zm) bad[1] = 1;
        /* Prop 2 on all colours */
        static int iscol[512]; memset(iscol, 0, sizeof iscol); for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) iscol[P[X][Y]] = 1;
        for (int C = 1; C <= Q; C++) if (iscol[C]) { if (!iscol[a[C]]) bad[0] = 1; if (((C >> z) & 1) != ((a[C] >> z) & 1)) bad[2] = 1; }
        /* Thm 3: psibar = a off P(N), identity on P(N) */
        int pb[256]; for (int X = 1; X <= Q; X++) pb[X] = (X & Am) ? a[X] : X;
        for (int X = 1; X <= Q && !bad[3]; X++) for (int Y = 1; Y <= Q; Y++) if (pb[PB[X][Y]] != PB[pb[X]][pb[Y]]) { bad[3] = 1; break; }
        /* Thm 4.1 */
        for (int j = 0; j < nK; j++) { int K = Kmask[j], uni = 0; for (int U = K; U; U = (U - 1) & K) uni |= imgset(a, U);
            int okK = 0; for (int l = 0; l < nK; l++) if (Kmask[l] == uni && __builtin_popcount(uni) == __builtin_popcount(K)) okK = 1;
            if (!okK) bad[4] = 1; }
    }
    /* orbits of singletons {t}, t in A */
    memset(colMers, 0, sizeof colMers);
    int cC = criterionC();
    for (int t = 0; t < n; t++) if (Am >> t & 1) {
        int want = (1 << __builtin_popcount(twinOf[t] & Am)) - 1;
        for (int U = 1; U <= Q; U++) if (eorb[U] == eorb[1 << t]) {
            if (qtwin_size(U) != want) bad[5] = 1;
            if (!passS(U)) bad[6] = 1;
            if (cC && !in_twin(U)) bad[7] = 1;
        }
    }
    /* Thm 4.3 for every light U inside a support class */
    for (int j = 0; j < nK; j++) { int K = Kmask[j]; for (int U = K; U; U = (U - 1) & K) if (!qtwin_inside(U, K)) bad[8] = 1; }
    /* exotic sanity: atomic colour {b}, b in S^2 \ z ... (incl. z) whose orbit has a non-singleton */
    { int ex = 0; for (int b = 0; b < n; b++) { int isp = 0; for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) if (T[x][y] == b) isp = 1;
        if (isp) for (int U = 1; U <= Q; U++) if (eorb[U] == eorb[1 << b] && __builtin_popcount(U) != 1) ex = 1; }
      bad[11] = ex; }
    for (int i = 0; i < 12; i++) if (bad[i]) { fails[i]++; if (i != 11) printf("FAIL %s k=%ld op=%d\n", fname[i], k, op); }
}
static void check_lemma1(long k, int op) {
    for (int X = 1; X <= Q; X++) {
        int cl[512] = {0}, cr[512] = {0}; long zfl = 0, zfr = 0;
        for (int Y = 1; Y <= Q; Y++) { cl[P[X][Y]]++; cr[P[Y][X]]++; if (!(P[X][Y] & Zm)) zfl++; if (!(P[Y][X] & Zm)) zfr++; }
        if (X & Zm) { for (int C = 1; C < 512; C++) if (C != Zm && ((cl[C] & 1) || (cr[C] & 1))) { fails[9]++; printf("FAIL Lemma1a k=%ld X=%d C=%d\n", k, X, C); } }
        int R = 0, L = 0; for (int y = 0; y < n; y++) { if (!(P[X][1 << y] & Zm)) R++; if (!(P[1 << y][X] & Zm)) L++; }
        if (zfl) { long s = 0; int odd = 0; for (int C = 1; C < 512; C++) if (!(C & Zm) && cl[C]) { s += cl[C]; if (cl[C] & 1) odd = 1; }
            if (s != (1L << R) - 1 || !odd) { fails[10]++; printf("FAIL Lemma1b k=%ld X=%d\n", k, X); } }
        if (zfr) { long s = 0; int odd = 0; for (int C = 1; C < 512; C++) if (!(C & Zm) && cr[C]) { s += cr[C]; if (cr[C] & 1) odd = 1; }
            if (s != (1L << L) - 1 || !odd) { fails[10]++; printf("FAIL Lemma1b' k=%ld X=%d\n", k, X); } }
        if ((X & Zm) && (zfl || zfr)) { fails[10]++; printf("FAIL z in X but z-free product\n"); }
    }
}
/* stabiliser in Sym(A) of a labelled table (A = 0..a-1), up to value relabelling */
static int aA;
static long stab_size(void) {
    int perm[8]; for (int i = 0; i < aA; i++) perm[i] = i; long cnt = 0;
    while (1) {
        int vm[8]; for (int i = 0; i < 8; i++) vm[i] = -1; int ok = 1;
        for (int x = 0; x < aA && ok; x++) for (int y = 0; y < aA && ok; y++) {
            int u = T[x][y], v = T[perm[x]][perm[y]];
            if ((u == z) != (v == z)) ok = 0; else if (u != z) { if (vm[u] < 0) vm[u] = v; else if (vm[u] != v) ok = 0; } }
        /* value map injective */
        if (ok) { int seen = 0; for (int u = 0; u < 8; u++) if (vm[u] >= 0) { if (seen >> vm[u] & 1) ok = 0; seen |= 1 << vm[u]; } }
        cnt += ok;
        int i = aA - 2; while (i >= 0 && perm[i] > perm[i + 1]) i--; if (i < 0) break;
        int j = aA - 1; while (perm[j] < perm[i]) j--; int t = perm[i]; perm[i] = perm[j]; perm[j] = t;
        for (int l = i + 1, r = aA - 1; l < r; l++, r--) { t = perm[l]; perm[l] = perm[r]; perm[r] = t; }
    }
    return cnt;
}
static uint64_t rs; static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

int main(int argc, char **argv) {
    const char *mode = argv[1]; n = atoi(argv[2]); Q = (1 << n) - 1;
    if (!strcmp(mode, "rand")) {
        int a = atoi(argv[3]), s = atoi(argv[4]); long count = atol(argv[5]); rs = 0x9E3779B97F4A7C15ULL ^ (uint64_t)atol(argv[6]) * 0x2545F4914F6CDD1DULL; aA = a;
        int doC = argc > 7 ? atoi(argv[7]) : 0;
        long tot = 0, ns = 0, cc = 0, pres = 0; double W = 0, Wns = 0, Wcc = 0; long stabhist[6] = {0};
        while (tot < count) {
            /* A = 0..a-1, z = a, values a+1..a+s-1, isolated annihilators after */
            for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) T[x][y] = a;
            int used = 0;
            for (int x = 0; x < a; x++) for (int y = 0; y < a; y++) { int v = (int)((rnd() >> 11) % (uint64_t)s); T[x][y] = v ? a + v : a; used |= 1 << v; }
            if ((used | 1) != (1 << s) - 1) continue;
            int okA = 1; for (int x = 0; x < a; x++) { int nz = 0; for (int y = 0; y < a; y++) if (T[x][y] != a || T[y][x] != a) nz = 1; if (!nz) okA = 0; } if (!okA) continue;
            tot++; structure();
            if (z != a || __builtin_popcount(Am) != a) { printf("structure mismatch\n"); exit(1); }
            long st = stab_size(); double w = (double)st;   /* class weight correction: P(class) ∝ 1/|stab| */
            W += w; stabhist[st >= 5 ? 5 : st]++;
            int nsp = !anysplit(); ns += nsp; if (nsp) Wns += w;
            if (doC && !nsp) { buildP(P, T); int c = criterionC(); cc += c; if (c) Wcc += w; }
            else if (nsp) { cc++; Wcc += w; }
        }
        printf("rand n=%d a=%d s=%d N=%ld | labelled: nosplit=%.5f  Cor5+C=%.6f | class-reweighted: nosplit=%.5f Cor5+C=%.6f | mean|stab|=%.5f  stab hist 1:%ld 2:%ld 3:%ld 4:%ld >=5:%ld\n",
               n, a, s, tot, (double)ns / tot, doC ? (double)cc / tot : -1.0, Wns / W, doC ? Wcc / W : -1.0, W / tot, stabhist[1], stabhist[2], stabhist[3], stabhist[4], stabhist[5]);
        return 0;
    }
    char p[512]; long sz, sz2;
    snprintf(p, sizeof p, "%s/au_n%d.tables", argv[3], n); uint8_t *tab = load(p, &sz);
    snprintf(p, sizeof p, "%s/au_n%d.sd", argv[3], n); uint8_t *sd = load(p, &sz2);
    long NR = sz / (n * n); if (sz2 != NR) { printf("sd size mismatch\n"); return 1; }
    long step = argc > 4 ? atol(argv[4]) : 1;
    static char only[2000000]; int useonly = 0;
    if (argc > 5) { FILE *lf = fopen(argv[5], "r"); long kk; int oo; useonly = 1; while (fscanf(lf, "%ld %d", &kk, &oo) == 2) only[kk] |= 1 << oo; fclose(lf); }
    long tot = 0, nmono = 0, nns = 0, ncC = 0, nmono_split = 0;
    static long strat[9][9][9][3];
    FILE *splitlist = (!strcmp(mode, "cov") && getenv("SPLITLIST")) ? fopen(getenv("SPLITLIST"), "w") : NULL;
    for (long k = 0; k < NR; k += (useonly ? 1 : step)) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        if (useonly && !(only[k] >> op & 1)) continue;
        for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) T[x][y] = op ? tab[k * n * n + y * n + x] : tab[k * n * n + x * n + y];
        if (!is3nil()) continue;
        tot++; structure();
        int s = 0; { int v = 0; for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) v |= 1 << T[x][y]; s = __builtin_popcount(v); }
        int a = __builtin_popcount(Am), nN = __builtin_popcount(Nm);
        int mo = mono(), nsp = !anysplit();
        nmono += mo; nns += nsp; if (mo && !nsp) nmono_split++;
        if (!strcmp(mode, "cov")) {
            strat[a][nN][s][0]++; if (nsp) strat[a][nN][s][1]++;
            int c = 1; if (!nsp) { if (splitlist) fprintf(splitlist, "%ld %d\n", k, op); buildP(P, T); c = criterionC(); }
            ncC += c; if (c) strat[a][nN][s][2]++;
            if (!c && getenv("SHOWC")) printf("NOT-C k=%ld op=%d\n", k, op);
        } else if (!strcmp(mode, "lem")) { buildP(P, T); check_lemma1(k, op); }
        else if (!strcmp(mode, "aut")) { if (Am == 0) continue; buildP(P, T); check_aut(k, op); }
    }
    if (splitlist) fclose(splitlist);
    printf("mode=%s n=%d objects(3-nil)=%ld mono(Thm6)=%ld nosplit(Cor5)=%ld mono-but-split=%ld", mode, n, tot, nmono, nns, nmono_split);
    if (!strcmp(mode, "cov")) { printf(" Cor5+CritC=%ld\n", ncC);
        for (int a = 0; a < 9; a++) for (int b = 0; b < 9; b++) for (int s = 0; s < 9; s++) if (strat[a][b][s][0])
            printf("  stratum a=%d |N|=%d s=%d : %ld  nosplit %ld (%.4f)  +C %ld (%.5f)\n", a, b, s, strat[a][b][s][0], strat[a][b][s][1], (double)strat[a][b][s][1] / strat[a][b][s][0], strat[a][b][s][2], (double)strat[a][b][s][2] / strat[a][b][s][0]); }
    else { printf("\n"); for (int i = 0; i < 12; i++) printf("  %-50s %ld\n", fname[i], fails[i]); }
    return 0;
}
