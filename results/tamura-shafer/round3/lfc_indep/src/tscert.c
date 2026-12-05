/* tscert.c -- independent per-semigroup certifier for the Tamura--Shafer
 * property of a 3-nilpotent semigroup S (order n <= 8).
 *
 * Written from round3/NOTES.md (Cor 5, (S1)-(S3), Cor 6 = Criterion C,
 * Thm 7 = LFC) with the referee fixes of round3/AUDIT_R3.md, and from the
 * paper (frame axioms F1-F3, Lemma 5.2/5.3).  It shares no code with
 * round3/src or round3/audit_r3/src.  See ../README.md for the step-by-step
 * mapping to the statements.
 *
 * Input stream (binary, default): records "1 byte n, then n*n bytes t[x][y]".
 * With -t: whitespace separated integers "n t00 t01 ... ".
 * Output per record: "<rec> <RESULT> [details]" where RESULT is one of
 *   NOT3NIL, CERTIFIED-by-Cor5, CERTIFIED-by-CritC, CERTIFIED-by-LFC, RESIDUAL.
 * Options: -t text input, -q print only records that are not Cor5,
 *          -s print nothing per record (summary only),
 *          -c sanity mode (check that the genuine Sigma passes the filters,
 *             is enumerated, reconstructs S and passes the frame axioms).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#define MAXN 8
#define MAXQ 256

/* ---------- arithmetic helpers ---------- */
static int lg1[MAXQ + 1];      /* lg1[c] = k if c = 2^k - 1, else -1 */
static int ismers(int c) { return lg1[c] >= 0; }

/* partition product lists: for order n and m parts, every partition
 * c1>=...>=cm>=1 of n gives the sorted multiset {prod_{i in J}(2^ci - 1)}. */
typedef struct { int cnt; int len; uint8_t *v; } PList; /* cnt lists of len */
static PList plist[MAXN + 1][MAXN + 1];

static int cmpu8(const void *a, const void *b) { return (int)*(const uint8_t *)a - (int)*(const uint8_t *)b; }

static void gen_parts(int n, int m, int rem, int maxp, int *c, int d) {
    if (d == m) {
        if (rem) return;
        PList *p = &plist[n][m];
        int len = (1 << m) - 1;
        p->v = realloc(p->v, (size_t)(p->cnt + 1) * len);
        uint8_t *w = p->v + (size_t)p->cnt * len;
        for (int J = 1; J <= len; J++) {
            int pr = 1;
            for (int i = 0; i < m; i++) if (J >> i & 1) pr *= (1 << c[i]) - 1;
            w[J - 1] = (uint8_t)pr;    /* pr <= 2^n - 1 <= 255 */
        }
        qsort(w, len, 1, cmpu8);
        p->len = len; p->cnt++;
        return;
    }
    for (int x = (maxp < rem ? maxp : rem); x >= 1; x--) { c[d] = x; gen_parts(n, m, rem - x, x, c, d + 1); }
}

static void init_tables(void) {
    for (int c = 0; c <= MAXQ; c++) lg1[c] = -1;
    for (int k = 0; k <= 8; k++) lg1[(1 << k) - 1] = k;
    int c[MAXN];
    for (int n = 1; n <= MAXN; n++) for (int m = 1; m <= n; m++) gen_parts(n, m, n, n, c, 0);
}

/* ---------- semigroup + power semigroup data ---------- */
typedef struct {
    int n, nq;
    uint8_t t[MAXN][MAXN];
    int z, Nmask, Amask, nN, nA;
    /* Colours are subsets of S^2; they are stored COMPRESSED: element v of S^2
     * is bit cmap[v], so colour masks are < nc = 2^|S^2|.  unc[c] = the colour
     * as a subset of S (a Q-element mask). */
    int s2, nc, cmap[MAXN];
    uint8_t unc[MAXQ];
    uint8_t R[MAXQ][MAXN], L[MAXQ][MAXN];   /* R[X][y] = X{y}, L[X][y] = {y}X (compressed) */
    uint64_t sR[MAXQ], sL[MAXQ];            /* packed R / L rows: Q-twin signature   */
    uint8_t PT[MAXQ][MAXQ];                 /* PT[X][Y] = XY (only built on demand)  */
    uint8_t cL[MAXQ][MAXQ], cR[MAXQ][MAXQ]; /* cL[X][C]=|N_C(X)|, cR[X][C]=|N'_C(X)|, C < nc */
    uint8_t mok[MAXQ];                      /* colour C: all |N_C(X)|,|N'_C(X)| Mersenne */
} PS;

static int is3nil(PS *s) {
    int n = s->n;
    s->z = s->t[s->t[0][0]][0];
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) {
        int xy = s->t[x][y];
        for (int w = 0; w < n; w++)
            if (s->t[xy][w] != s->z || s->t[x][s->t[y][w]] != s->z) return 0;
    }
    return 1;
}

static void basic(PS *s) {
    int n = s->n;
    s->nq = 1 << n;
    s->Nmask = 0;
    for (int x = 0; x < n; x++) {
        int ann = 1;
        for (int y = 0; y < n; y++) if (s->t[x][y] != s->z || s->t[y][x] != s->z) ann = 0;
        if (ann) s->Nmask |= 1 << x;
    }
    s->Amask = (s->nq - 1) & ~s->Nmask;
    s->nN = __builtin_popcount(s->Nmask);
    s->nA = n - s->nN;
    /* S^2 and the compressed colour coordinates */
    int sq = 0;
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) sq |= 1 << s->t[x][y];
    s->s2 = 0;
    for (int v = 0; v < n; v++) s->cmap[v] = (sq >> v & 1) ? s->s2++ : -1;
    s->nc = 1 << s->s2;
    for (int c = 0; c < s->nc; c++) {
        int m = 0;
        for (int v = 0; v < n; v++) if (s->cmap[v] >= 0 && (c >> s->cmap[v] & 1)) m |= 1 << v;
        s->unc[c] = (uint8_t)m;
    }
}

static void build_rows(PS *s) {
    int n = s->n;
    for (int X = 1; X < s->nq; X++) {
        int lo = __builtin_ctz(X), rest = X & (X - 1);
        uint64_t a = 0, b = 0;
        for (int y = 0; y < n; y++) {
            s->R[X][y] = (uint8_t)((rest ? s->R[rest][y] : 0) | (1u << s->cmap[s->t[lo][y]]));
            s->L[X][y] = (uint8_t)((rest ? s->L[rest][y] : 0) | (1u << s->cmap[s->t[y][lo]]));
            a |= (uint64_t)s->R[X][y] << (8 * y);
            b |= (uint64_t)s->L[X][y] << (8 * y);
        }
        s->sR[X] = a; s->sL[X] = b;
    }
}

/* Fibre counts without the full product table.  For fixed X, XY = U_{y in Y} X{y}.
 * With D(B) = #{y : X{y} subset of B}, the number of nonempty Y with XY subset of B
 * is 2^D(B) - 1, and |N_C(X)| is its Moebius inversion over B subset of C. */
static void fib_row(int n, int s2, const uint8_t *v, uint8_t *out) {
    int nc = 1 << s2, D[MAXQ];
    memset(D, 0, sizeof(int) * nc);
    for (int y = 0; y < n; y++) D[v[y]]++;
    for (int i = 0; i < s2; i++) for (int B = 0; B < nc; B++) if (B >> i & 1) D[B] += D[B ^ (1 << i)];
    for (int B = 0; B < nc; B++) D[B] = (1 << D[B]) - 1;
    for (int i = 0; i < s2; i++) for (int B = 0; B < nc; B++) if (B >> i & 1) D[B] -= D[B ^ (1 << i)];
    for (int C = 0; C < nc; C++) {
        if (D[C] < 0 || D[C] > 255) { fprintf(stderr, "internal: fibre count %d\n", D[C]); exit(2); }
        out[C] = (uint8_t)D[C];
    }
}

static void build_full(PS *s) {
    int nq = s->nq, nc = s->nc;
    for (int X = 1; X < nq; X++) { fib_row(s->n, s->s2, s->R[X], s->cL[X]); fib_row(s->n, s->s2, s->L[X], s->cR[X]); }
    for (int C = 1; C < nc; C++) {
        int ok = 1;
        for (int X = 1; X < nq && ok; X++) if (!ismers(s->cL[X][C]) || !ismers(s->cR[X][C])) ok = 0;
        s->mok[C] = (uint8_t)ok;
    }
}

/* full product table, only for the rare residual candidates (F1x, P-invariant) */
static void build_PT(PS *s) {
    int nq = s->nq;
    for (int X = 1; X < nq; X++) {
        uint8_t *row = s->PT[X];
        row[0] = 0;
        for (int Y = 1; Y < nq; Y++) row[Y] = (uint8_t)(row[Y & (Y - 1)] | s->R[X][__builtin_ctz(Y)]);
    }
}

static int prodc(PS *s, int U, int V) {
    int c = 0;
    for (int v = 0; v < s->n; v++) if (V >> v & 1) c |= s->R[U][v];
    return c;
}

static int twins_el(PS *s, int a, int b) {
    for (int y = 0; y < s->n; y++) if (s->t[a][y] != s->t[b][y] || s->t[y][a] != s->t[y][b]) return 0;
    return 1;
}

/* |Q-twin class of U| computed over all of Q */
static int qtwin_size(PS *s, int U) {
    int c = 0;
    for (int X = 1; X < s->nq; X++) if (s->sR[X] == s->sR[U] && s->sL[X] == s->sL[U]) c++;
    return c;
}

/* (S2) for one side: cnt = fibre-count row of U */
static int s2_side(PS *s, const uint8_t *cnt) {
    uint8_t v[MAXQ]; int f = 0;
    for (int C = 1; C < s->nc; C++) if (cnt[C]) v[f++] = cnt[C];
    int m = lg1[f];
    if (m < 1 || m > s->nN) return 0;
    qsort(v, f, 1, cmpu8);
    PList *p = &plist[s->n][m];
    for (int i = 0; i < p->cnt; i++) if (!memcmp(v, p->v + (size_t)i * p->len, f)) return 1;
    return 0;
}

/* ---------- isomorphism of 3-nilpotent tables ---------- */
static int iA1[MAXN], iA2[MAXN], ina, ial[MAXN], ibeta[MAXN], ibinv[MAXN], iused[MAXN];
static PS *I1, *I2;

static int iso_rec(int i) {
    if (i == ina) return 1;
    int a = iA1[i];
    for (int j = 0; j < ina; j++) {
        if (iused[j]) continue;
        int b = iA2[j];
        ial[i] = b;
        /* check pairs (a_i, a_k), (a_k, a_i) for k <= i, maintaining beta */
        int setv[2 * MAXN + 2], ns = 0, ok = 1;
        for (int k = 0; k <= i && ok; k++) {
            for (int side = 0; side < 2 && ok; side++) {
                int v1 = side ? I1->t[iA1[k]][a] : I1->t[a][iA1[k]];
                int v2 = side ? I2->t[ial[k]][b] : I2->t[b][ial[k]];
                if (v1 == I1->z || v2 == I2->z) { if (!(v1 == I1->z && v2 == I2->z)) ok = 0; continue; }
                if (ibeta[v1] >= 0) { if (ibeta[v1] != v2) ok = 0; }
                else if (ibinv[v2] >= 0) ok = 0;
                else { ibeta[v1] = v2; ibinv[v2] = v1; setv[ns++] = v1; }
            }
        }
        if (ok) { iused[j] = 1; if (iso_rec(i + 1)) return 1; iused[j] = 0; }
        for (int q = 0; q < ns; q++) { ibinv[ibeta[setv[q]]] = -1; ibeta[setv[q]] = -1; }
    }
    return 0;
}

/* s1, s2 must be 3-nilpotent with basic() done */
static int iso3(PS *s1, PS *s2) {
    if (s1->n != s2->n || s1->nA != s2->nA) return 0;
    I1 = s1; I2 = s2; ina = 0;
    int k = 0;
    for (int x = 0; x < s1->n; x++) if (s1->Amask >> x & 1) iA1[ina++] = x;
    for (int x = 0; x < s2->n; x++) if (s2->Amask >> x & 1) iA2[k++] = x;
    for (int x = 0; x < MAXN; x++) { ibeta[x] = ibinv[x] = -1; iused[x] = 0; }
    return iso_rec(0);
}

/* ---------- exact P-invariant (sound for "P(S) and P(S') differ") ---------- */
#define SIGW (2 + 2 * MAXQ)
static int cmp_sig(const void *a, const void *b) { return memcmp(a, b, SIGW * sizeof(uint16_t)) ; }
static int cmp_u32(const void *a, const void *b) { uint32_t x = *(const uint32_t *)a, y = *(const uint32_t *)b; return x < y ? -1 : x > y; }

static uint16_t sigA[MAXQ][SIGW], sigB[MAXQ][SIGW], sigAs[MAXQ][SIGW], sigBs[MAXQ][SIGW];
static uint16_t colA[MAXQ], colB[MAXQ];

/* level 0: (ann?, |twin class|, sorted left fibre sizes, sorted right fibre sizes) */
static void sig0(PS *s, uint16_t sg[][SIGW]) {
    for (int X = 1; X < s->nq; X++) {
        uint16_t *w = sg[X - 1];
        memset(w, 0, SIGW * sizeof(uint16_t));
        w[0] = (X & s->Amask) ? 1 : 0;
        w[1] = (uint16_t)qtwin_size(s, X);
        uint8_t a[MAXQ], b[MAXQ]; int fa = 0, fb = 0;
        for (int C = 1; C < s->nc; C++) { if (s->cL[X][C]) a[fa++] = s->cL[X][C]; if (s->cR[X][C]) b[fb++] = s->cR[X][C]; }
        qsort(a, fa, 1, cmpu8); qsort(b, fb, 1, cmpu8);
        for (int i = 0; i < fa; i++) w[2 + i] = (uint16_t)(a[i] + 1);
        for (int i = 0; i < fb; i++) w[2 + MAXQ + i] = (uint16_t)(b[i] + 1);
    }
}

/* refinement: new sig = (old colour, sorted {(col Y, col XY)}, sorted {(col Y, col YX)}) */
static void sig_ref(PS *s, const uint16_t *col, uint16_t sg[][SIGW]) {
    int nq = s->nq;
    uint32_t a[MAXQ], b[MAXQ];
    for (int X = 1; X < nq; X++) {
        for (int Y = 1; Y < nq; Y++) {
            a[Y - 1] = ((uint32_t)col[Y] << 16) | col[s->unc[s->PT[X][Y]]];
            b[Y - 1] = ((uint32_t)col[Y] << 16) | col[s->unc[s->PT[Y][X]]];
        }
        qsort(a, nq - 1, 4, cmp_u32); qsort(b, nq - 1, 4, cmp_u32);
        uint16_t *w = sg[X - 1];
        memset(w, 0, SIGW * sizeof(uint16_t));
        w[0] = col[X];
        /* pack pairs into 16 bits: colours < 256 each */
        for (int i = 0; i < nq - 1; i++) {
            w[1 + i] = (uint16_t)(((a[i] >> 16) << 8) | (a[i] & 0xff));
            w[1 + MAXQ + i] = (uint16_t)(((b[i] >> 16) << 8) | (b[i] & 0xff));
        }
    }
}

/* assign colours = rank of signature in the common sorted distinct list.
 * returns 1 if the sorted multisets differ (=> P(A) !~ P(B)). */
static int rank_common(int m, uint16_t sa[][SIGW], uint16_t sb[][SIGW], uint16_t *ca, uint16_t *cb) {
    memcpy(sigAs, sa, sizeof(uint16_t) * SIGW * m);
    memcpy(sigBs, sb, sizeof(uint16_t) * SIGW * m);
    qsort(sigAs, m, sizeof sigAs[0], cmp_sig);
    qsort(sigBs, m, sizeof sigBs[0], cmp_sig);
    if (memcmp(sigAs, sigBs, sizeof(uint16_t) * SIGW * m)) return 1;
    /* distinct list in sigAs; colour of X = 1 + index in distinct list (0 = unused) */
    int d = 0;
    for (int i = 0; i < m; i++) if (i == 0 || cmp_sig(sigAs[i], sigAs[i - 1])) memcpy(sigBs[d++], sigAs[i], sizeof sigAs[0]);
    for (int X = 0; X < m; X++) {
        uint16_t *p = bsearch(sa[X], sigBs, d, sizeof sigBs[0], cmp_sig); ca[X + 1] = (uint16_t)((p - &sigBs[0][0]) / SIGW + 1);
        uint16_t *q = bsearch(sb[X], sigBs, d, sizeof sigBs[0], cmp_sig); cb[X + 1] = (uint16_t)((q - &sigBs[0][0]) / SIGW + 1);
    }
    return 0;
}

/* returns the round (1..) at which the invariant separates, or 0 if it does not */
static int pinv_differs(PS *a, PS *b, int rounds) {
    int m = a->nq - 1;
    sig0(a, sigA); sig0(b, sigB);
    if (rank_common(m, sigA, sigB, colA, colB)) return 1;
    for (int r = 0; r < rounds; r++) {
        colA[0] = colB[0] = 0;
        sig_ref(a, colA, sigA); sig_ref(b, colB, sigB);
        if (rank_common(m, sigA, sigB, colA, colB)) return 2 + r;
    }
    return 0;
}

/* ---------- certification ---------- */
static PS SS, ST;          /* S and the reconstruction S_Sigma */
static int opt_check = 0;

typedef struct { uint8_t rep; int k; uint64_t sR, sL; } Cls;
#define MAXCL 64
#define MAXSC 4
static int nsplit, splitK[MAXSC], splitSz[MAXSC];
static Cls scl[MAXSC][MAXCL]; static int nscl[MAXSC];
static Cls fixedc[MAXN]; static int nfixed;
static Cls chosen[MAXN]; static int nchosen;

/* per-S candidate outcome counters */
static long c_cand, c_F4, c_iso, c_ax, c_res, c_resF1x, c_resInv;
static char resbuf[4096]; static int reslen;
/* global stats */
static long g_sanity_fail;

static int in_chosen(PS *s, int X) {
    for (int i = 0; i < nchosen; i++) if (s->sR[X] == chosen[i].sR && s->sL[X] == chosen[i].sL) return 1;
    return 0;
}

/* frame axioms F1 (single fibres), F2, F3 (Sigma_F = union of chosen classes) */
static int axioms_base(PS *s, const uint8_t *Fl, int nF) {
    for (int i = 0; i < nF; i++) if (!s->mok[Fl[i]]) return 0;
    int want = 0;
    for (int i = 0; i < nchosen; i++) want += (1 << chosen[i].k) - 1;
    int got = 0;
    for (int X = 1; X < s->nq; X++) {
        int lam = 0, rho = 0;
        for (int i = 0; i < nF; i++) { lam += lg1[s->cL[X][Fl[i]]]; rho += lg1[s->cR[X][Fl[i]]]; }
        if (lam > s->n || rho > s->n) return 0;
        if (lam == s->n && rho == s->n && (X & s->Amask)) {
            if (!in_chosen(s, X)) return 0;
            got++;
        }
    }
    return got == want;
}

/* F1 intersections (stronger than the paper's (F1) second clause, still
 * necessary): for P,P' in F, all X,W, both sides: |N_P(X) cap N_P'(W)| Mersenne. */
static uint64_t bsF[2 * MAXN * MAXQ][4];
static int axioms_F1x(PS *s, const uint8_t *Fl, int nF) {
    int nq = s->nq, ns = 0;
    memset(bsF, 0, sizeof(uint64_t) * 4 * 2 * nF * nq);
    for (int X = 1; X < nq; X++) for (int Y = 1; Y < nq; Y++) {
        int c = s->PT[X][Y];
        for (int i = 0; i < nF; i++) if (Fl[i] == c) {
            bsF[(2 * i) * nq + X][Y >> 6] |= 1ull << (Y & 63);      /* N_P(X) ∋ Y  */
            bsF[(2 * i + 1) * nq + Y][X >> 6] |= 1ull << (X & 63);  /* N'_P(Y) ∋ X */
        }
    }
    ns = 2 * nF * nq;
    for (int u = 0; u < ns; u++) {
        if ((u % nq) == 0) continue;
        uint64_t *p = bsF[u];
        if (!(p[0] | p[1] | p[2] | p[3])) continue;
        for (int v = u + 1; v < ns; v++) {
            if ((v % nq) == 0) continue;
            uint64_t *q = bsF[v];
            int c = __builtin_popcountll(p[0] & q[0]) + __builtin_popcountll(p[1] & q[1]) +
                    __builtin_popcountll(p[2] & q[2]) + __builtin_popcountll(p[3] & q[3]);
            if (!ismers(c)) return 0;
        }
    }
    return 1;
}

static void eval_sigma(void) {
    PS *s = &SS;
    c_cand++;
    uint8_t inF[MAXQ] = {0}, Fl[MAXQ], idx[MAXQ]; int nF = 0;
    int Z = 1 << s->cmap[s->z];
    inF[Z] = 1; idx[Z] = 0; Fl[nF++] = (uint8_t)Z;
    for (int i = 0; i < nchosen; i++) for (int j = 0; j < nchosen; j++) {
        int c = prodc(s, chosen[i].rep, chosen[j].rep);
        if (!inF[c]) { inF[c] = 1; idx[c] = (uint8_t)nF; Fl[nF++] = (uint8_t)c; }
    }
    if (nF > s->nN) { c_F4++; return; }
    /* build S_Sigma: 0 = z, 1..nF-1 colours, nF..nN-1 isolated, then generators */
    PS *t = &ST;
    t->n = s->n;
    memset(t->t, 0, sizeof t->t);
    int gcls[MAXN], g = s->nN;
    for (int i = 0; i < nchosen; i++) for (int r = 0; r < chosen[i].k; r++) gcls[g++] = i;
    if (g != s->n) { fprintf(stderr, "internal: generator count %d != n\n", g); exit(2); }
    for (int a = s->nN; a < s->n; a++) for (int b = s->nN; b < s->n; b++)
        t->t[a][b] = idx[prodc(s, chosen[gcls[a]].rep, chosen[gcls[b]].rep)];
    if (!is3nil(t)) { fprintf(stderr, "internal: S_Sigma not 3-nil\n"); exit(2); }
    basic(t);
    if (iso3(t, s)) { c_iso++; return; }
    if (!axioms_base(s, Fl, nF)) { c_ax++; return; }
    c_res++;
    build_PT(s);
    int f1x = axioms_F1x(s, Fl, nF);
    if (!f1x) c_resF1x++;
    build_rows(t); build_full(t); build_PT(t);
    int pd = pinv_differs(s, t, 2);
    if (pd) c_resInv++;
    if (reslen < (int)sizeof resbuf - 400) {
        reslen += snprintf(resbuf + reslen, sizeof resbuf - reslen, " cand[F={");
        for (int i = 0; i < nF; i++) reslen += snprintf(resbuf + reslen, sizeof resbuf - reslen, "%s%x", i ? "," : "", s->unc[Fl[i]]);
        reslen += snprintf(resbuf + reslen, sizeof resbuf - reslen, "} Sigma={");
        for (int i = 0; i < nchosen; i++) reslen += snprintf(resbuf + reslen, sizeof resbuf - reslen, "%s%x:%d", i ? "," : "", chosen[i].rep, chosen[i].k);
        reslen += snprintf(resbuf + reslen, sizeof resbuf - reslen, "} S_Sigma=");
        for (int a = 0; a < t->n; a++) { for (int b = 0; b < t->n; b++) reslen += snprintf(resbuf + reslen, sizeof resbuf - reslen, "%d", t->t[a][b]); if (a < t->n - 1) resbuf[reslen++] = '.'; }
        reslen += snprintf(resbuf + reslen, sizeof resbuf - reslen, " F1x=%s Pinv=%s]", f1x ? "pass" : "FAIL", pd ? (pd == 1 ? "differ@0" : pd == 2 ? "differ@1" : "differ@2") : "agree");
    }
}

static void rec_split(int si);
static void rec_choose(int si, int j, int rem) {
    if (rem == 0) { rec_split(si + 1); return; }
    for (int i = j; i < nscl[si]; i++) {
        if (scl[si][i].k > rem) continue;
        chosen[nchosen++] = scl[si][i];
        rec_choose(si, i + 1, rem - scl[si][i].k);
        nchosen--;
    }
}
static void rec_split(int si) {
    if (si == nsplit) { eval_sigma(); return; }
    rec_choose(si, 0, splitSz[si]);
}

enum { R_NOT3NIL, R_COR5, R_CRITC, R_LFC, R_RES };
static const char *rname[] = { "NOT3NIL", "CERTIFIED-by-Cor5", "CERTIFIED-by-CritC", "CERTIFIED-by-LFC", "RESIDUAL" };
static int last_mono, last_nF1xonly, last_invonly;

static int certify(char *detail, size_t dsz) {
    PS *s = &SS;
    detail[0] = 0;
    if (!is3nil(s)) return R_NOT3NIL;
    basic(s);
    int n = s->n;
    /* Theorem 6 (row/column monochromatic): statistics only */
    last_mono = 1;
    for (int x = 0; x < n && last_mono; x++) {
        int vr = -1, vc = -1;
        for (int y = 0; y < n; y++) {
            int a = s->t[x][y], b = s->t[y][x];
            if (a != s->z) { if (vr >= 0 && vr != a) last_mono = 0; vr = a; }
            if (b != s->z) { if (vc >= 0 && vc != b) last_mono = 0; vc = b; }
        }
    }
    /* support classes of A: same zero pattern of row and column */
    int nk = 0, Kmask[MAXN], Krz[MAXN], Kcz[MAXN];
    for (int a = 0; a < n; a++) {
        if (!(s->Amask >> a & 1)) continue;
        int rz = 0, cz = 0;
        for (int y = 0; y < n; y++) { if (s->t[a][y] == s->z) rz |= 1 << y; if (s->t[y][a] == s->z) cz |= 1 << y; }
        int k;
        for (k = 0; k < nk; k++) if (Krz[k] == rz && Kcz[k] == cz) break;
        if (k == nk) { Krz[nk] = rz; Kcz[nk] = cz; Kmask[nk] = 0; nk++; }
        Kmask[k] |= 1 << a;
    }
    int split[MAXN], anysplit = 0, nonsplitA = 0;
    for (int k = 0; k < nk; k++) {
        int first = __builtin_ctz(Kmask[k]);
        split[k] = 0;
        for (int a = 0; a < n; a++) if ((Kmask[k] >> a & 1) && !twins_el(s, first, a)) split[k] = 1;
        if (split[k]) anysplit = 1; else nonsplitA |= Kmask[k];
    }
    if (!anysplit) return R_COR5;                  /* Corollary 5 */

    /* power semigroup data */
    build_rows(s); build_full(s);
    int Z = 1 << s->cmap[s->z];
    /* (S1)-(S3) on every U in every split class; collect Q-twin classes */
    nsplit = 0; nfixed = 0;
    int critC = 1;
    for (int k = 0; k < nk; k++) {
        if (!split[k]) {
            int a = __builtin_ctz(Kmask[k]);
            Cls c = { (uint8_t)(1 << a), __builtin_popcount(Kmask[k]), s->sR[1 << a], s->sL[1 << a] };
            fixedc[nfixed++] = c;
            continue;
        }
        if (nsplit >= MAXSC) { fprintf(stderr, "too many split classes\n"); exit(2); }
        int si = nsplit++;
        splitK[si] = Kmask[k]; splitSz[si] = __builtin_popcount(Kmask[k]); nscl[si] = 0;
        for (int U = Kmask[k]; U; U = (U - 1) & Kmask[k]) {
            /* S1 */
            int ts = qtwin_size(s, U);
            int kk = lg1[ts];
            int pass = (kk >= 1);
            /* S2 both sides */
            if (pass) pass = s2_side(s, s->cL[U]) && s2_side(s, s->cR[U]);
            /* S3: neighbours y in non-split support classes */
            if (pass) for (int y = 0; y < n && pass; y++) if (nonsplitA >> y & 1) {
                int c1 = s->R[U][y], c2 = s->L[U][y];
                if (c1 != Z && !s->mok[c1]) pass = 0;
                if (c2 != Z && !s->mok[c2]) pass = 0;
            }
            /* is U inside one S-twin class? */
            int lo = __builtin_ctz(U), trivial = 1;
            for (int a = 0; a < n; a++) if ((U >> a & 1) && !twins_el(s, lo, a)) trivial = 0;
            if (opt_check && trivial) {
                /* U subset of [a] => its Q-twin class is P([a]); filters must pass */
                int tw = 0; for (int a = 0; a < n; a++) if (twins_el(s, lo, a) && (s->Amask >> a & 1)) tw++;
                if (!pass || kk != tw) { g_sanity_fail++; fprintf(stderr, "SANITY: genuine class rejected U=%x\n", U); }
            }
            if (!pass) continue;
            if (!trivial) critC = 0;
            int d;
            for (d = 0; d < nscl[si]; d++) if (scl[si][d].sR == s->sR[U] && scl[si][d].sL == s->sL[U]) break;
            if (d == nscl[si]) {
                if (nscl[si] >= MAXCL) { fprintf(stderr, "too many classes\n"); exit(2); }
                Cls c = { (uint8_t)U, kk, s->sR[U], s->sL[U] };
                scl[si][nscl[si]++] = c;
            }
        }
    }
    if (opt_check) {
        /* genuine Sigma: all S-twin classes; must pass base axioms */
        nchosen = 0;
        int seen = 0;
        for (int a = 0; a < n; a++) if ((s->Amask >> a & 1) && !(seen >> a & 1)) {
            int m = 0; for (int b = 0; b < n; b++) if ((s->Amask >> b & 1) && twins_el(s, a, b)) m |= 1 << b;
            seen |= m;
            Cls c = { (uint8_t)(1 << a), __builtin_popcount(m), s->sR[1 << a], s->sL[1 << a] };
            chosen[nchosen++] = c;
        }
        uint8_t inF[MAXQ] = {0}, Fl[MAXQ]; int nF = 0;
        inF[Z] = 1; Fl[nF++] = (uint8_t)Z;
        for (int i = 0; i < nchosen; i++) for (int j = 0; j < nchosen; j++) {
            int c = prodc(s, chosen[i].rep, chosen[j].rep);
            if (!inF[c]) { inF[c] = 1; Fl[nF++] = (uint8_t)c; }
        }
        if (!axioms_base(s, Fl, nF)) { g_sanity_fail++; fprintf(stderr, "SANITY: genuine Sigma fails axioms\n"); }
    }
    if (critC) return R_CRITC;                     /* Corollary 6 */

    /* LFC enumeration (Theorem 7) */
    c_cand = c_F4 = c_iso = c_ax = c_res = c_resF1x = c_resInv = 0;
    reslen = 0; resbuf[0] = 0;
    nchosen = 0;
    for (int i = 0; i < nfixed; i++) chosen[nchosen++] = fixedc[i];
    rec_split(0);
    if (opt_check && c_iso == 0) { g_sanity_fail++; fprintf(stderr, "SANITY: no candidate reconstructs S\n"); }
    snprintf(detail, dsz, "cand=%ld F4=%ld iso=%ld axioms=%ld resid=%ld", c_cand, c_F4, c_iso, c_ax, c_res);
    if (c_res == 0) return R_LFC;
    last_nF1xonly = (c_resF1x == c_res);
    last_invonly = (c_resInv == c_res);
    size_t l = strlen(detail);
    snprintf(detail + l, dsz - l, " resid_killed_by_F1x=%ld resid_Pinv_differs=%ld%s%s", c_resF1x, c_resInv,
             c_resInv == c_res ? " [SETTLED: every residual S_Sigma has P(S_Sigma) !~ P(S) by the exact invariant]" :
             " [OPEN: some residual candidate not separated]", resbuf);
    return R_RES;
}

int main(int argc, char **argv) {
    int text = 0, quiet = 0, silent = 0;
    const char *fn = NULL;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-t")) text = 1;
        else if (!strcmp(argv[i], "-q")) quiet = 1;
        else if (!strcmp(argv[i], "-s")) silent = 1;
        else if (!strcmp(argv[i], "-c")) opt_check = 1;
        else fn = argv[i];
    }
    FILE *f = fn ? fopen(fn, "rb") : stdin;
    if (!f) { perror(fn); return 1; }
    init_tables();
    long cnt[5] = {0}, mono = 0, recn = 0, resF1x = 0, resInv = 0;
    double tsplit = 0;
    char detail[8192];
    clock_t t0 = clock();
    for (;;) {
        int n;
        if (text) { if (fscanf(f, "%d", &n) != 1) break; }
        else { int c = fgetc(f); if (c == EOF) break; n = c; }
        if (n < 1 || n > MAXN) { fprintf(stderr, "bad n=%d at rec %ld\n", n, recn); return 1; }
        SS.n = n;
        for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) {
            int v;
            if (text) { if (fscanf(f, "%d", &v) != 1) { fprintf(stderr, "truncated\n"); return 1; } }
            else { v = fgetc(f); if (v == EOF) { fprintf(stderr, "truncated\n"); return 1; } }
            if (v < 0 || v >= n) { fprintf(stderr, "bad entry at rec %ld\n", recn); return 1; }
            SS.t[x][y] = (uint8_t)v;
        }
        clock_t a = clock();
        int r = certify(detail, sizeof detail);
        if (r != R_COR5 && r != R_NOT3NIL) tsplit += (double)(clock() - a) / CLOCKS_PER_SEC;
        cnt[r]++;
        if (r != R_NOT3NIL && last_mono) mono++;
        if (r == R_RES) { if (last_nF1xonly) resF1x++; if (last_invonly) resInv++; }
        if (!silent && !(quiet && r == R_COR5)) printf("%ld %s%s%s\n", recn, rname[r], detail[0] ? " " : "", detail);
        recn++;
    }
    double tt = (double)(clock() - t0) / CLOCKS_PER_SEC;
    long nil = recn - cnt[R_NOT3NIL];
    fprintf(stderr, "SUMMARY records=%ld 3nil=%ld Thm6(mono)=%ld Cor5=%ld CritC=%ld LFC=%ld RESIDUAL=%ld"
                    " (residual all-cands-killed-by-F1x=%ld, all-cands-Pinv-differ=%ld) not3nil=%ld\n",
            recn, nil, mono, cnt[R_COR5], cnt[R_CRITC], cnt[R_LFC], cnt[R_RES], resF1x, resInv, cnt[R_NOT3NIL]);
    fprintf(stderr, "CUMULATIVE Cor5=%ld Cor5+CritC=%ld +LFC=%ld\n", cnt[R_COR5], cnt[R_COR5] + cnt[R_CRITC], cnt[R_COR5] + cnt[R_CRITC] + cnt[R_LFC]);
    long nsplitS = cnt[R_CRITC] + cnt[R_LFC] + cnt[R_RES];
    fprintf(stderr, "TIME total=%.2fs (%.0f tables/s) split-S=%ld in %.2fs (%.1f us each)%s\n", tt, recn / (tt > 0 ? tt : 1e-9),
            nsplitS, tsplit, nsplitS ? 1e6 * tsplit / nsplitS : 0.0, opt_check ? " [check mode]" : "");
    if (opt_check) fprintf(stderr, "SANITY failures=%ld\n", g_sanity_fail);
    return 0;
}
