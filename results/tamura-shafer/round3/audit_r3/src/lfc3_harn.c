/* lfc.c -- localized frame certificate for 3-nilpotent S (n <= 8).
 * Theory (round3/NOTES.md): any iso psi: P(T) -> P(S) maps, for each support class K of S
 * (elements of A = S \ Ann S with identical zero pattern of row and column), P(K_T) onto P(K_S), and
 * maps T-twin classes P([t]) onto Q_S-twin classes inside P(K_S).  Hence psi(Sigma_T) is one of the
 * "candidate generator systems" Sigma enumerated here, and T ~= S_Sigma.  S is certified if every candidate
 * Sigma either reconstructs S (S_Sigma ~= S) or is invalid (|F| > |N|).  Candidates with S_Sigma !~= S are
 * reported as RESIDUAL (they need a further test, e.g. P(S_Sigma) !~= P(S)).
 * Modes:  lfc lib n dir [k0 k1]     -- library tables (au_n{n}.tables + opposites)
 *         lfc rand n a s count seed -- random labelled tables: A = {0..a-1}, zero = a, nonzero values a+1..a+s-1 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static int n; static uint8_t T[8][8];
static int z, Am, Nm;            /* zero, mask of A, mask of N */
/* --- magma isomorphism (backtracking) --- */
static int A_[8][8], B_[8][8], mp[8], used[8];
static int full_check(int m) { for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) if (mp[A_[x][y]] != B_[mp[x]][mp[y]]) return 0; return 1; }
static int bt(int i, int m) {
    if (i == m) return full_check(m);
    for (int v = 0; v < m; v++) if (!used[v]) {
        mp[i] = v; int ok = 1;
        for (int j = 0; j <= i && ok; j++) { int a = A_[i][j], b = A_[j][i];
            if (a <= i && mp[a] != B_[v][mp[j]]) ok = 0; if (b <= i && mp[b] != B_[mp[j]][v]) ok = 0; }
        if (ok) { used[v] = 1; if (bt(i+1, m)) { used[v] = 0; return 1; } used[v] = 0; }
    }
    return 0;
}
static int iso_magma(uint8_t a[8][8], uint8_t b[8][8], int m) {
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) { A_[x][y] = a[x][y]; B_[x][y] = b[x][y]; }
    memset(used, 0, sizeof used); return bt(0, m);
}
/* --- structure --- */
static int is3nil(void) { int c = T[T[0][0]][0];
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) for (int w = 0; w < n; w++) if (T[T[x][y]][w] != c) return 0; return 1; }
static int setprod(int U, int V) { int r = 0; for (int x = 0; x < n; x++) if (U >> x & 1) for (int y = 0; y < n; y++) if (V >> y & 1) r |= 1 << T[x][y]; return r; }
static int Am_dummy;
static int ncls_K, Kmask[8];      /* support classes */
static int split[8];
/* candidate classes inside P(K): reps and k (size = 2^k - 1) */
static int cRep[8][64], cK[8][64], cN[8];
static int chosen[8][8], nch[8];  /* chosen class indices per K */
static long stat_triv;
static long stat_cands, stat_resid, stat_invalid, stat_axfail;
static uint8_t SF[8][8];
static int Qn; static uint16_t PRT[256][256]; static int sigcls_ok;
static void buildP(void) { Qn = (1 << n) - 1; static uint16_t lx[8][256];
    for (int x = 0; x < n; x++) { lx[x][0] = 0; for (int m = 1; m <= Qn; m++) lx[x][m] = lx[x][m & (m-1)] | (1u << T[x][__builtin_ctz(m)]); }
    for (int X = 1; X <= Qn; X++) for (int Y = 1; Y <= Qn; Y++) { int r = 0; for (int x = 0; x < n; x++) if (X >> x & 1) r |= lx[x][Y]; PRT[X][Y] = r; } }

/* F-independent filter: the row (Y -> UY) and column (Y -> YU) fibre-size multisets of U must have the
 * "singleton form" {prod_{i in J} (2^{c_i}-1) : J nonempty subset of [m]} with sum c_i = n, as for every
 * singleton of every 3-nilpotent T (the image of a T-singleton under psi is a Q_S-twin of U). */
static int cmpi(const void *a, const void *b) { return *(const int*)a - *(const int*)b; }
static int prodform(int *f, int k) {
    int m = 0; while ((1 << m) - 1 < k) m++; if ((1 << m) - 1 != k) return 0;
    if (m > __builtin_popcount(Nm)) return 0;  /* a row of T has at most |T^2| <= |N_T| = |N_S| distinct values */
    qsort(f, k, sizeof(int), cmpi);
    /* choose m indices (combinations) as single-value fibres; each must be 2^c-1 */
    int idx[16]; for (int i = 0; i < m; i++) idx[i] = i;
    while (1) {
        int ok = 1, sumc = 0, c[16];
        for (int i = 0; i < m && ok; i++) { int v = f[idx[i]] + 1; if (v & (v-1)) ok = 0; else { c[i] = __builtin_ctz(v); sumc += c[i]; } }
        if (ok && sumc == n) {
            int g[64], ng = 0; for (int J = 1; J < (1 << m); J++) { long p = 1; for (int i = 0; i < m; i++) if (J >> i & 1) p *= (1L << c[i]) - 1; g[ng++] = (int)p; }
            qsort(g, ng, sizeof(int), cmpi); if (!memcmp(g, f, sizeof(int) * k)) return 1; }
        int i = m - 1; while (i >= 0 && idx[i] == k - m + i) i--; if (i < 0) break;
        idx[i]++; for (int j = i + 1; j < m; j++) idx[j] = idx[j-1] + 1;
    }
    return 0;
}
static int singleton_like(int U) {
    static int cntL[1 << 9], cntR[1 << 9]; memset(cntL, 0, sizeof cntL); memset(cntR, 0, sizeof cntR);
    for (int Y = 1; Y <= Qn; Y++) { cntL[PRT[U][Y]]++; cntR[PRT[Y][U]]++; }
    int fl[64], fr[64], kl = 0, kr = 0;
    for (int c = 1; c < (1 << n); c++) { if (cntL[c]) { if (kl == 64) return 0; fl[kl++] = cntL[c]; } if (cntR[c]) { if (kr == 64) return 0; fr[kr++] = cntR[c]; } }
    return prodform(fl, kl) && prodform(fr, kr);
}

/* F-independent colour test: an image of an atomic colour has |N_P(X)|, |N'_P(X)| of the form 2^k-1 for all X */
static int colok_cache[1 << 9];
static int colour_ok(int P) {
    if (colok_cache[P]) return colok_cache[P] > 0;
    int ok = 1;
    for (int X = 1; X <= Qn && ok; X++) { int a = 1, b = 1; for (int Y = 1; Y <= Qn; Y++) { a += PRT[X][Y] == P; b += PRT[Y][X] == P; } if ((a & (a-1)) || (b & (b-1))) ok = 0; }
    colok_cache[P] = ok ? 1 : -1; return ok;
}
static int nonsplit_elt;  /* mask of elements of A lying in non-split support classes */
static int neighbours_ok(int U) {
    for (int y = 0; y < n; y++) if (nonsplit_elt >> y & 1) {
        int c1 = PRT[U][1 << y], c2 = PRT[1 << y][U];
        if (!(c1 & (1 << z)) && !colour_ok(c1)) return 0;
        if (!(c2 & (1 << z)) && !colour_ok(c2)) return 0; }
    return 1;
}
/* frame axioms for F = col[0..nc): Mersenne counts for every X, lam/rho <= n, and
 * {X not annihilator : lam = rho = n} == union of Q-twin classes of the chosen reps */
static int axioms(int *col, int nc, int *rep, int g) {
    static int inF[512]; memset(inF, 0, sizeof inF); for (int i = 0; i < nc; i++) inF[col[i]] = i + 1;
    for (int X = 1; X <= Qn; X++) {
        int cl[64] = {0}, cr[64] = {0};
        for (int Y = 1; Y <= Qn; Y++) { int a = inF[PRT[X][Y]], b = inF[PRT[Y][X]]; if (a) cl[a-1]++; if (b) cr[b-1]++; }
        int lam = 0, rho = 0;
        for (int i = 0; i < nc; i++) { int c = cl[i] + 1, d = cr[i] + 1; if ((c & (c-1)) || (d & (d-1))) return 0; lam += __builtin_ctz(c); rho += __builtin_ctz(d); }
        if (lam > n || rho > n) return 0;
        int inSig = (X & Am) && lam == n && rho == n;
        /* is X a Q-twin of some rep? */
        int tw = 0;
        for (int i = 0; i < g && !tw; i++) { int R = rep[i], ok = 1;
            for (int Y = 1; Y <= Qn && ok; Y++) if (PRT[X][Y] != PRT[R][Y] || PRT[Y][X] != PRT[Y][R]) ok = 0; tw = ok; }
        if (inSig != tw) return 0;
    }
    return 1;
}
static int residual_here; static long iso_here; static long H_noiso=0, H_singfail=0;
static void build_and_test(void) {
    /* generator list: (rep, multiplicity k) */
    int rep[8], mult[8], g = 0;
    for (int i = 0; i < ncls_K; i++) {
        if (!split[i]) { rep[g] = Kmask[i]; mult[g++] = __builtin_popcount(Kmask[i]); }
        else for (int j = 0; j < nch[i]; j++) { rep[g] = cRep[i][chosen[i][j]]; mult[g++] = cK[i][chosen[i][j]]; }
    }
    int col[64], nc = 0; col[nc++] = 1 << z;
    int pt[8], np = 0; for (int i = 0; i < g; i++) for (int k = 0; k < mult[i]; k++) pt[np++] = i;
    int idx[8][8];
    for (int i = 0; i < g; i++) for (int j = 0; j < g; j++) { int c = setprod(rep[i], rep[j]), f = -1;
        for (int q = 0; q < nc; q++) if (col[q] == c) f = q; if (f < 0) { f = nc; col[nc++] = c; } idx[i][j] = f; }
    stat_cands++;
    int nN = __builtin_popcount(Nm);
    if (nc > nN || np + nN != n) { stat_invalid++; return; }
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) SF[x][y] = (x < np && y < np) ? np + idx[pt[x]][pt[y]] : np;
    if (iso_magma(SF, T, n)) { iso_here++; return; }
    if (!axioms(col, nc, rep, g)) { stat_axfail++; return; }
    stat_resid++; residual_here = 1;
    if (getenv("SHOWRES")) { printf("RESCAND S="); for (int x = 0; x < n; x++) { for (int y = 0; y < n; y++) printf("%d", T[x][y]); printf(x < n-1 ? "," : ""); }
        printf(" SF="); for (int x = 0; x < n; x++) { for (int y = 0; y < n; y++) printf("%d", SF[x][y]); printf(x < n-1 ? "," : ""); } printf("\n"); }
}
static void rec(int i) {
    if (i == ncls_K) { build_and_test(); return; }
    if (!split[i]) { rec(i+1); return; }
    /* choose a set of distinct classes with sum k = |K|, indices increasing */
    int need = __builtin_popcount(Kmask[i]);
    /* iterative DFS over subsets */
    int stack[8], top = 0, sum = 0; stack[0] = -1;
    while (1) {
        int nxt = stack[top] + 1; int found = 0;
        for (; nxt < cN[i]; nxt++) if (sum + cK[i][nxt] <= need) { found = 1; break; }
        if (!found) { if (top == 0) break; top--; sum -= cK[i][chosen[i][top]]; continue; }
        stack[top] = nxt; chosen[i][top] = nxt; sum += cK[i][nxt];
        if (sum == need) { nch[i] = top + 1; rec(i+1); sum -= cK[i][nxt]; continue; }
        top++; stack[top] = nxt;  /* next index must exceed current */
    }
}
/* returns: 0 certified directly (no split class), 1 certified by LFC, 2 residual */
static int certify(void) {
    z = T[T[0][0]][0]; Nm = 0;
    for (int x = 0; x < n; x++) { int ann = 1; for (int y = 0; y < n; y++) if (T[x][y] != z || T[y][x] != z) ann = 0; if (ann) Nm |= 1 << x; }
    Am = ((1 << n) - 1) & ~Nm;
    ncls_K = 0; int seen = 0, anysplit = 0;
    for (int a = 0; a < n; a++) if ((Am >> a & 1) && !(seen >> a & 1)) {
        int K = 0, sp = 0;
        for (int b = 0; b < n; b++) if (Am >> b & 1) { int same = 1, tw = 1;
            for (int y = 0; y < n; y++) { if ((T[a][y] != z) != (T[b][y] != z) || (T[y][a] != z) != (T[y][b] != z)) same = 0;
                if (T[a][y] != T[b][y] || T[y][a] != T[y][b]) tw = 0; }
            if (same) { K |= 1 << b; if (!tw) sp = 1; } }
        seen |= K; Kmask[ncls_K] = K; split[ncls_K] = sp; anysplit |= sp; ncls_K++;
    }
    if (!anysplit) return 0;
    buildP(); memset(colok_cache, 0, sizeof colok_cache);
    nonsplit_elt = 0; for (int i = 0; i < ncls_K; i++) if (!split[i]) nonsplit_elt |= Kmask[i];
    for (int i = 0; i < ncls_K; i++) if (split[i]) {
        /* Q-twin classes inside P(K): signature = (Uy, yU) for all y */
        int K = Kmask[i], sub[64], ns = 0; long sig[64][16];
        for (int U = K; U; U = (U - 1) & K) sub[ns++] = U;
        for (int s = 0; s < ns; s++) for (int y = 0; y < n; y++) { sig[s][2*y] = setprod(sub[s], 1 << y); sig[s][2*y+1] = setprod(1 << y, sub[s]); }
        int cls[64]; for (int s = 0; s < ns; s++) cls[s] = -1; cN[i] = 0;
        for (int s = 0; s < ns; s++) if (cls[s] < 0) { int sz = 0;
            for (int t = s; t < ns; t++) if (cls[t] < 0 && !memcmp(sig[s], sig[t], sizeof(long) * 2 * n)) { cls[t] = cN[i]; sz++; }
            int c = sz + 1; if (!(c & (c - 1)) && singleton_like(sub[s]) && neighbours_ok(sub[s])) { cRep[i][cN[i]] = sub[s]; cK[i][cN[i]] = __builtin_ctz(c); cN[i]++; }
            else { /* class size not 2^k-1: unusable; mark by not adding */ for (int t = s; t < ns; t++) if (cls[t] == cN[i]) cls[t] = 99; } }
    }
    for (int i = 0; i < ncls_K; i++) if (split[i]) for (int t = 0; t < n; t++) if (Kmask[i] >> t & 1) { int found = 0;
        for (int c = 0; c < cN[i]; c++) { int R = cRep[i][c], ok = 1; for (int y = 0; y < n; y++) if (setprod(R, 1<<y) != setprod(1<<t, 1<<y) || setprod(1<<y, R) != setprod(1<<y, 1<<t)) ok = 0; if (ok) found = 1; }
        if (!found) H_singfail++; }
    { int triv = 1;
      for (int i = 0; i < ncls_K && triv; i++) if (split[i]) for (int c = 0; c < cN[i] && triv; c++) {
          int U = cRep[i][c], a = __builtin_ctz(U);
          for (int b = 0; b < n; b++) if (U >> b & 1) for (int y = 0; y < n; y++) if (T[a][y] != T[b][y] || T[y][a] != T[y][b]) triv = 0; }
      if (triv) { stat_triv++; return 1; } }
    residual_here = 0; iso_here = 0; rec(0);
    if (!iso_here) { H_noiso++; }
    return residual_here ? 2 : 1;
}
static uint64_t rs; static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
int main(int argc, char **argv) {
    long cnt[3] = {0}, tot = 0;
    if (!strcmp(argv[1], "lib")) {
        n = atoi(argv[2]); char p[256]; snprintf(p, sizeof p, "%s/au_n%d.tables", argv[3], n);
        FILE *f = fopen(p, "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f); uint8_t *tab = malloc(sz); fread(tab, 1, sz, f); fclose(f);
        snprintf(p, sizeof p, "%s/au_n%d.sd", argv[3], n); f = fopen(p, "rb"); uint8_t *sd = malloc(sz / (n*n)); fread(sd, 1, sz / (n*n), f); fclose(f);
        long N = sz / (n*n);
        for (long k = 0; k < N; k++) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
            for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) T[x][y] = op ? tab[k*n*n + y*n + x] : tab[k*n*n + x*n + y];
            if (!is3nil()) continue; tot++;
            int r = certify(); cnt[r]++;
            if (r == 2 && getenv("SHOWRES")) printf("RESIDUAL k=%ld op=%d\n", k, op);
        }
    } else {
        n = atoi(argv[2]); int a = atoi(argv[3]), s = atoi(argv[4]); long count = atol(argv[5]); rs = 88172645463325252ULL ^ atol(argv[6]);
        while (tot < count) {
            /* elements 0..a-1 generators, a = zero, a+1..a+s-1 nonzero values, rest isolated annihilators */
            for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) T[x][y] = a;
            int used_v = 0;
            for (int x = 0; x < a; x++) for (int y = 0; y < a; y++) { int v = rnd() % s; T[x][y] = v ? a + v : a; if (v) used_v |= 1 << v; }
            if (used_v != ((1 << s) - 2)) continue;
            int okA = 1; for (int x = 0; x < a; x++) { int nz = 0; for (int y = 0; y < a; y++) if (T[x][y] != a || T[y][x] != a) nz = 1; if (!nz) okA = 0; }
            if (!okA) continue;
            tot++; int r = certify(); cnt[r]++;
            if (r == 2 && getenv("SHOWRES")) { printf("RESIDUAL"); for (int x = 0; x < a; x++) { printf(" "); for (int y = 0; y < a; y++) printf("%c", T[x][y] == a ? '.' : 'a' + T[x][y] - a - 1); } printf("\n"); }
        }
    }
    printf("HARNESS: split S with no iso candidate=%ld, singleton classes rejected by filters=%ld\n", H_noiso, H_singfail);
    printf("n=%d total=%ld no-split=%ld LFC-certified=%ld residual=%ld | candidates=%ld invalid(|F|>|N|)=%ld iso=%ld axiom-fail=%ld residual-candidates=%ld | split-S with only trivial singleton-like classes=%ld\n",
           n, tot, cnt[0], cnt[1], cnt[2], stat_cands, stat_invalid, stat_cands-stat_invalid-stat_axfail-stat_resid, stat_axfail, stat_resid, stat_triv);
    return 0;
}
