/* frames: complete per-S certificate of global determinism for 3-nilpotent S.
 *
 * Theorem R (one-sided reduction): S,T 3-nilpotent, psi: P(T) -> P(S) iso.  Put F = psi(A_T), A_T = atomic
 * colours {g} (g in T^2) of P(T).  Then T is isomorphic to the semigroup S_F reconstructed from (P(S), F):
 *   lam_F(X) = sum_{P in F} log2(|N_P(X)|+1), rho_F likewise on the right (N_P(X) = {Y : XY = P});
 *   Sigma_F = {X not in Ann : lam_F(X) = rho_F(X) = n};  S_F = (one point per element of each twin class of
 *   size 2^k-1 in Sigma_F: k points) u F u (|N| - |F| extra annihilators), products = colours of products.
 * F necessarily satisfies the frame axioms checked below (all invariant under iso, true for A_T in P(T)).
 * Hence: if every frame F of P(S) has S_F ~= S, then S is globally determined (against all T; T is
 * 3-nilpotent by the detection lemma).
 * Candidate colours for F: Pi = colours passing the necessary tests (sizes 2^k-1, parity of intersections with
 * zero-ideals and same-colour ideals) -- every atomic colour of every P(T) passes them.
 * Enumeration: all F subset Pi with Z in F (pruned by lam_F, rho_F <= n for all X).
 * Output: number of S, number certified with unique frame-type, frames found, any frame with S_F !~= S.  */
#include "common.h"
static u128 NL[256][128], NR[256][128];
static int lg2p1(u128 v) { int c = pc128(v) + 1; if (c & (c-1)) return -1; return __builtin_ctz(c); }
static inline int okc(u128 v) { int c = pc128(v); return c == 0 || (c & 1); }
static int Nn, AnnMask[128];
static uint8_t SF[8][8]; static int nSF;
/* isomorphism test of two n-element magmas by backtracking */
static int A_[8][8], B_[8][8], mp[8], used[8];
static int full_check(int m);
static int bt(int i, int m) {
    if (i == m) return full_check(m);
    for (int v = 0; v < m; v++) if (!used[v]) {
        mp[i] = v; int ok = 1;
        for (int j = 0; j <= i && ok; j++) {
            int a = A_[i][j], b = A_[j][i];
            if (a <= i && mp[a] != B_[v][mp[j]]) ok = 0;
            if (b <= i && mp[b] != B_[mp[j]][v]) ok = 0;
            /* products landing at indices > i are checked later when that index is mapped */
        }
        if (ok) { used[v] = 1; if (bt(i+1, m)) { used[v] = 0; return 1; } used[v] = 0; }
    }
    return 0;
}
static int full_check(int m) { for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) if (mp[A_[x][y]] != B_[mp[x]][mp[y]]) return 0; return 1; }
static int iso_magma(uint8_t a[8][8], uint8_t b[8][8], int m) {
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) { A_[x][y] = a[x][y]; B_[x][y] = b[x][y]; }
    memset(used, 0, sizeof used);
    /* bt checks a constraint only once both factors and the product index are mapped; finish with full check */
    return bt(0, m);
}
static int g_rep[128], g_csz[128], g_ncls;
/* build S_F; returns 0 if axioms fail */
static int recon(int *F, int nf, int verbose) {
    int lam[128], rho[128];
    for (int X = 1; X <= Q; X++) { lam[X] = rho[X] = 0;
        for (int i = 0; i < nf; i++) { int a = lg2p1(NL[F[i]][X]), b = lg2p1(NR[F[i]][X]); if (a < 0 || b < 0) return 0; lam[X] += a; rho[X] += b; }
        if (lam[X] > n || rho[X] > n) return 0; }
    int inSig[128]; for (int X = 1; X <= Q; X++) inSig[X] = !AnnMask[X] && lam[X] == n && rho[X] == n;
    /* twin classes of Sigma_F */
    int cls[128], ncls = 0, rep[128], csz[128];
    for (int X = 1; X <= Q; X++) cls[X] = -1;
    for (int X = 1; X <= Q; X++) if (inSig[X] && cls[X] < 0) {
        rep[ncls] = X; csz[ncls] = 0;
        for (int Y = X; Y <= Q; Y++) if (inSig[Y] && cls[Y] < 0) { int tw = 1; for (int W = 1; W <= Q && tw; W++) if (PR[X][W] != PR[Y][W] || PR[W][X] != PR[W][Y]) tw = 0; if (tw) { cls[Y] = ncls; csz[ncls]++; } }
        ncls++; }
    g_ncls = ncls; for (int c = 0; c < ncls; c++) { g_rep[c] = rep[c]; g_csz[c] = csz[c]; }
    int tot = 0, ks[128]; for (int c = 0; c < ncls; c++) { int s = csz[c] + 1; if (s & (s-1)) return 0; ks[c] = __builtin_ctz(s); tot += ks[c]; }
    if (tot != n - Nn) return 0;
    if (nf > Nn) return 0;
    /* products in F, and F = {Z} u Sigma Sigma */
    int inF[256] = {0}, hit[256] = {0}; for (int i = 0; i < nf; i++) inF[F[i]] = 1;
    for (int c = 0; c < ncls; c++) for (int d = 0; d < ncls; d++) { int P = PR[rep[c]][rep[d]]; if (!inF[P]) return 0; hit[P] = 1; }
    int Z = 1 << zero_of(); hit[Z] = 1; for (int i = 0; i < nf; i++) if (!hit[F[i]]) return 0;
    /* build S_F: points 0..tot-1 from classes, then colours, then extra annihilators */
    int pt2cls[8], p = 0; for (int c = 0; c < ncls; c++) for (int i = 0; i < ks[c]; i++) pt2cls[p++] = c;
    int colidx[256]; int q = tot; for (int i = 0; i < nf; i++) colidx[F[i]] = q++;
    int zi = colidx[Z];
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) SF[x][y] = (x < tot && y < tot) ? colidx[PR[rep[pt2cls[x]]][rep[pt2cls[y]]]] : zi;
    nSF = n; return 1;
}

/* exact (hash-free) isomorphism invariant of P(.) used to discard fake frames:
 * sorted list over X of the vector (sorted row-fibre sizes, sorted column-fibre sizes, #factorisations of X, #square roots of X) */
static int prof[128][2*128+2], profn;
static int cmpint2(const void *a, const void *b) { int x = *(const int*)a, y = *(const int*)b; return (x > y) - (x < y); }
static int cmpprof(const void *a, const void *b) { return memcmp(a, b, sizeof(prof[0])); }
static void pinv(uint8_t pr[128][128], int (*out)[2*128+2]) {
    for (int X = 1; X <= Q; X++) { int fl[256] = {0}, fr[256] = {0}; int *o = out[X-1]; memset(o, 0, sizeof(prof[0]));
        for (int Y = 1; Y <= Q; Y++) { fl[pr[X][Y]]++; fr[pr[Y][X]]++; }
        int a = 0, b = 0, ra[256], rb[256]; for (int v = 0; v < 256; v++) { if (fl[v]) ra[a++] = fl[v]; if (fr[v]) rb[b++] = fr[v]; }
        qsort(ra, a, sizeof(int), cmpint2); qsort(rb, b, sizeof(int), cmpint2);
        for (int i = 0; i < a; i++) o[i] = ra[i]; for (int i = 0; i < b; i++) o[128+i] = rb[i]; }
    for (int Y = 1; Y <= Q; Y++) for (int Z = 1; Z <= Q; Z++) { int v = pr[Y][Z]; if (v) { out[v-1][256]++; if (Y == Z) out[v-1][257]++; } }
    qsort(out, Q, sizeof(prof[0]), cmpprof);
}
static uint8_t PR2[128][128]; static int prof2[128][2*128+2];
/* returns 1 if P(S_F) is certainly NOT isomorphic to P(S) */
static int fake_frame(void) {
    static uint8_t lx[8][128];
    for (int x = 0; x < n; x++) { lx[x][0] = 0; for (int m = 1; m <= Q; m++) { int y = __builtin_ctz(m); lx[x][m] = lx[x][m & (m-1)] | (1u << SF[x][y]); } }
    for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) { int r = 0; for (int x = 0; x < n; x++) if (X >> x & 1) r |= lx[x][Y]; PR2[X][Y] = r; }
    pinv(PR, prof); pinv(PR2, prof2);
    return memcmp(prof, prof2, sizeof(int)*(2*128+2)*Q) != 0;
}

static int g_inSig[128];
static void dumpf(int *F, int nf) {
    int z = zero_of(); int Nm = 0;
    for (int x = 0; x < n; x++) { int ann = 1; for (int y = 0; y < n; y++) if (T[x][y] != z || T[y][x] != z) ann = 0; if (ann) Nm |= 1 << x; }
    printf("  FRAME F={"); for (int i = 0; i < nf; i++) printf(" %x", F[i]); printf(" }  iso=%d\n", iso_magma(SF, T, n));
    printf("   S_F:"); for (int x = 0; x < n; x++) { printf(" "); for (int y = 0; y < n; y++) printf("%d", SF[x][y]); } printf("\n");
    printf("   Sigma_F reps (twin classes, as masks over S):");
    for (int c = 0; c < g_ncls; c++) printf(" [%x size %d]", g_rep[c], g_csz[c]); printf("\n");
}
int main(int argc, char **argv) {
    n = atoi(argv[1]); Q = (1 << n) - 1; char p[256]; long sz, sz2;
    snprintf(p, sizeof p, "%s/au_n%d.tables", argv[2], n); uint8_t *tab = load(p, &sz);
    snprintf(p, sizeof p, "%s/au_n%d.sd", argv[2], n); uint8_t *sd = load(p, &sz2);
    long N = sz / (n*n), k0 = argc > 4 ? atol(argv[3]) : 0, k1 = argc > 4 ? atol(argv[4]) : N;
    long fakes = 0, nil3 = 0, certPi = 0, framesExtra = 0, sExotic = 0, bad = 0, sanity = 0, maxPi = 0, enumd = 0;
    static char only[1000000]; int useonly = 0; if (getenv("ONLY")) { FILE *lf = fopen(getenv("ONLY"), "r"); long kk; int oo; useonly = 1; while (fscanf(lf, "%ld %d", &kk, &oo) == 2) only[kk] |= 1 << oo; fclose(lf); }
    for (long k = k0; k < k1 && k < N; k++) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        if (useonly && !(only[k] >> op & 1)) continue;
        set_table(tab + k*n*n, op); if (!is3nil()) continue; nil3++; build_P();
        int z = zero_of(), Zm = 1 << z;
        static int iscol[256]; memset(iscol, 0, sizeof iscol);
        for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) iscol[PR[X][Y]] = 1;
        for (int P = 1; P < 256; P++) if (iscol[P]) for (int X = 1; X <= Q; X++) NL[P][X] = NR[P][X] = 0;
        for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) { NL[PR[X][Y]][X] |= (u128)1 << Y; NR[PR[Y][X]][X] |= (u128)1 << Y; }
        int annc = 0; for (int X = 1; X <= Q; X++) { AnnMask[X] = 1; for (int Y = 1; Y <= Q; Y++) if (PR[X][Y] != Zm || PR[Y][X] != Zm) { AnnMask[X] = 0; break; } annc += AnnMask[X]; }
        Nn = __builtin_ctz(annc + 1);
        int Pi[256], nPi = 0, atomic[256], extra = 0;
        for (int P = 1; P < 256; P++) if (iscol[P]) {
            int pass = 1;
            for (int X = 1; X <= Q && pass; X++) if (lg2p1(NL[P][X]) < 0 || lg2p1(NR[P][X]) < 0) pass = 0;
            for (int X = 1; X <= Q && pass; X++) for (int W = 1; W <= Q && pass; W++) {
                u128 a = NL[P][X], b = NR[P][X], zl = NL[Zm][W], zr = NR[Zm][W], c = NL[P][W], d = NR[P][W];
                if (!okc(a & zl) || !okc(a & zr) || !okc(b & zl) || !okc(b & zr) || !okc(a & c) || !okc(b & d) || !okc(a & d) || !okc(b & c)) pass = 0; }
            int at = __builtin_popcount(P) == 1;
            if (at && !pass) { printf("ERROR atomic colour fails test k=%ld\n", k); bad++; }
            if (pass) { atomic[nPi] = at; Pi[nPi++] = P; extra += !at; }
        }
        if (nPi > maxPi) maxPi = nPi;
        /* sanity: frame = all atomic colours reconstructs S */
        { int F[256], nf = 0; for (int i = 0; i < nPi; i++) if (atomic[i]) F[nf++] = Pi[i];
          if (!recon(F, nf, 0) || !iso_magma(SF, T, n)) { printf("ERROR sanity k=%ld op=%d\n", k, op); bad++; } else sanity++; }
        if (!extra) { certPi++; continue; }
        /* enumerate frames containing Z and at least one non-atomic colour */
        int others[256], no = 0, zpos = -1; for (int i = 0; i < nPi; i++) if (Pi[i] == Zm) zpos = i; else others[no++] = Pi[i];
        if (no > 24) { printf("SKIP too many candidates k=%ld op=%d no=%d\n", k, op, no); bad++; continue; }
        int exoticHere = 0;
        for (long msk = 1; msk < (1L << no); msk++) {
            int F[64], nf = 0, hasExtra = 0; F[nf++] = Zm;
            for (int i = 0; i < no; i++) if (msk >> i & 1) { F[nf++] = others[i]; if (__builtin_popcount(others[i]) != 1) hasExtra = 1; }
            if (!hasExtra) continue;
            enumd++;
            if (!recon(F, nf, 0)) continue;
            framesExtra++; exoticHere = 1; if (getenv("DUMPF")) dumpf(F, nf);
            if (!iso_magma(SF, T, n)) { if (fake_frame()) fakes++; else { printf("UNRESOLVED FRAME: S_F !~= S but P-invariants agree  k=%ld op=%d\n", k, op); bad++; } }
        }
        sExotic += exoticHere;
        if (exoticHere && getenv("LIST_NONATOMIC")) { printf("NONATOMIC-FRAME k=%ld op=%d S:", k, op); for (int x = 0; x < n; x++) { printf(" "); for (int y = 0; y < n; y++) printf("%d", T[x][y]); } printf("\n"); }
        if (!exoticHere) certPi++;
    }
    printf("n=%d range=[%ld,%ld) 3-nil=%ld  sanity(A_S reconstructs S)=%ld  certified(no non-atomic frame)=%ld  S with non-atomic frames=%ld (frames=%ld, all reconstruct S unless reported)  subsets tried=%ld  max|Pi|=%ld  fake frames (S_F !~= S, P(S_F) !~= P(S) by exact invariant)=%ld  problems=%ld\n",
           n, k0, k1, nil3, sanity, certPi, sExotic, framesExtra, enumd, maxPi, fakes, bad);
    return bad ? 3 : 0;
}
