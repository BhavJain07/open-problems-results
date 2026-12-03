/* ad_nil3.c -- AUDIT2 checks of the 3-nilpotent claims (own code).
 *  mode ex5 : build the order-5 example and the map described in nil3/THEORY.md Prop. 7, verify it is an
 *             automorphism of P(S) entry by entry; also search (own decider) for automorphisms {a} -> {a,b}.
 *  mode ex6 : order-6 commutative example: own search for an automorphism moving {a} to a non-singleton.
 *  mode census <n> <dir> : for every 3-nilpotent S of order n (library + opposites of non-self-dual),
 *             (i) row/column-monochromatic count, (ii) exotic count: some automorphism of P(S) maps an atomic
 *             colour {b} (b in S^2) to a non-singleton -- decided with own iso decider with initial colours.
 *  mode rc <n> <dir> : only (i). */
#include <stdio.h>
#include "ad_piso.h"
static int n; static uint8_t T[8][8]; static mag_t PS;
static int decide_init(mag_t A, mag_t B, uint64_t *ca, uint64_t *cb) {
    PNODES = 0; if (!refine2(A, B, ca, cb, 1)) return 0; int r = psearch(A, B, ca, cb, 0); return r;
}
static int is3nil(void) { int c = T[T[0][0]][0]; for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) for (int w = 0; w < n; w++) if (T[T[x][y]][w] != c) return 0; return 1; }
static int rowcol_mono(void) { int z = T[T[0][0]][0];
    for (int x = 0; x < n; x++) { int vr = -1, vc = -1; for (int y = 0; y < n; y++) { int a = T[x][y], b = T[y][x];
        if (a != z) { if (vr >= 0 && vr != a) return 0; vr = a; } if (b != z) { if (vc >= 0 && vc != b) return 0; vc = b; } } }
    return 1; }
/* exotic: exists automorphism mapping {b} to non-singleton colour P */
static int exotic(int verbose) {
    int Q = (1 << n) - 1; static int iscol[256]; memset(iscol, 0, sizeof iscol);
    for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) iscol[PS[X][Y]] = 1;
    for (int b = 0; b < n; b++) if (iscol[1 << b]) for (int P = 1; P <= Q; P++) if (iscol[P] && __builtin_popcount(P) > 1) {
        uint64_t ca[256] = {0}, cb[256] = {0}; ca[1 << b] = 12345; cb[P] = 12345;
        int r = decide_init(PS, PS, ca, cb);
        if (r < 0) { printf("UNDECIDED b=%d P=%d\n", b, P); return -1; }
        if (r == 1) { if (verbose) printf("  automorphism maps {%d} -> mask %d\n", b, P); return 1; }
    }
    return 0;
}
int main(int argc, char **argv) {
    if (!strcmp(argv[1], "ex5")) {
        /* S = {0,1,2,a=3,b=4}: aa = ab = 1, ba = bb = 2, rest 0 */
        n = 5; memset(T, 0, sizeof T); T[3][3] = T[3][4] = 1; T[4][3] = T[4][4] = 2;
        printf("3-nilpotent: %d, row/col-monochromatic: %d\n", is3nil(), rowcol_mono());
        powerset_mag(5, T, PS); int Q = 31;
        /* map from THEORY.md: A-part U = X n {a,b}; pi swaps {a} <-> {a,b}, fixes {b}; if U nonempty X -> pi(U) u (X n B);
         * if U empty (X subset of B={0,1,2}): the part X n {1,2} = f(U') is replaced by f(pi(U')), f(U) = {1 if a in U, 2 if b in U}. */
        int A_ = (1<<3)|(1<<4), a = 1<<3, b = 1<<4, one = 1<<1, two = 1<<2;
        int map[256] = {0};
        for (int X = 1; X <= Q; X++) { int U = X & A_, W = X & ~A_;
            int pi = U == a ? (a|b) : U == (a|b) ? a : U;
            if (U) map[X] = pi | W;
            else { int nz = W & (one|two); int Uq = ((nz & one) ? a : 0) | ((nz & two) ? b : 0);
                   int piq = Uq == a ? (a|b) : Uq == (a|b) ? a : Uq; int f = ((piq & a) ? one : 0) | ((piq & b) ? two : 0);
                   map[X] = f | (W & 1); } }
        int seen[256] = {0}, bij = 1; for (int X = 1; X <= Q; X++) { if (map[X] < 1 || map[X] > Q || seen[map[X]]) bij = 0; else seen[map[X]] = 1; }
        long bad = 0; for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) if (map[PS[X][Y]] != PS[map[X]][map[Y]]) bad++;
        printf("THEORY map: bijection=%d, entries checked=%d, violations=%ld; map({a})=mask %d ({a,b}=%d), map({1})=mask %d ({1,2}=%d)\n", bij, Q*Q, bad, map[a], a|b, map[one], one|two);
        /* own search: automorphism with {a} -> {a,b}, and with {1} -> {1,2} */
        uint64_t ca[256] = {0}, cb[256] = {0}; ca[a] = 7; cb[a|b] = 7; printf("own search: automorphism {a}->{a,b} exists: %d\n", decide_init(PS, PS, ca, cb));
        uint64_t cc[256] = {0}, cd[256] = {0}; cc[one] = 7; cd[one|two] = 7; printf("own search: automorphism {1}->{1,2} exists: %d\n", decide_init(PS, PS, cc, cd));
        printf("exotic (atomic colour -> non-singleton): %d\n", exotic(1));
        return 0;
    }
    if (!strcmp(argv[1], "ex6")) {
        n = 6; memset(T, 0, sizeof T); T[4][4] = 1; T[4][5] = T[5][4] = 3; T[5][5] = 2;
        printf("3-nilpotent: %d, commutative: 1, row/col-monochromatic: %d\n", is3nil(), rowcol_mono());
        powerset_mag(6, T, PS);
        uint64_t ca[256] = {0}, cb[256] = {0}; int a = 1 << 4, b = 1 << 5; ca[a] = 7; cb[a|b] = 7;
        printf("own search: automorphism {a}->{a,b} exists: %d\n", decide_init(PS, PS, ca, cb));
        uint64_t cc[256] = {0}, cd[256] = {0}; cc[1<<1] = 7; cd[(1<<1)|(1<<2)|(1<<3)] = 7;
        printf("own search: automorphism {1}->{1,2,3} exists: %d\n", decide_init(PS, PS, cc, cd));
        printf("exotic: %d\n", exotic(1));
        return 0;
    }
    n = atoi(argv[2]); char p[512]; snprintf(p, sizeof p, "%s/au_n%d.tables", argv[3], n);
    FILE *f = fopen(p, "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f); uint8_t *tab = malloc(sz); if (fread(tab, 1, sz, f) != (size_t)sz) return 1; fclose(f);
    snprintf(p, sizeof p, "%s/au_n%d.sd", argv[3], n); f = fopen(p, "rb"); uint8_t *sd = malloc(sz / (n*n)); if (fread(sd, 1, sz / (n*n), f) != (size_t)(sz / (n*n))) return 1; fclose(f);
    long N = sz / (n*n), tot = 0, nil = 0, rc = 0, ex = 0, und = 0; int doex = !strcmp(argv[1], "census") || !strcmp(argv[1], "censuslist");
    static char only[2000000][2]; int useonly = 0; if (!strcmp(argv[1], "censuslist")) { useonly = 1; FILE *lf = fopen(argv[4], "r"); long kk; int oo; while (fscanf(lf, "%ld %d", &kk, &oo) == 2) only[kk][oo] = 1; fclose(lf); }
    for (long k = 0; k < N; k++) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        tot++; for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) T[x][y] = op ? tab[k*n*n + y*n + x] : tab[k*n*n + x*n + y];
        if (useonly && !only[k][op]) continue;
        if (!is3nil()) continue; nil++; rc += rowcol_mono();
        if (doex) { powerset_mag(n, T, PS); int e = exotic(0); if (e < 0) und++; if (e == 1) { ex++; printf("EXOTIC k=%ld op=%d\n", k, op); } }
    }
    printf("n=%d semigroups(up to iso)=%ld 3-nil=%ld row/col-monochromatic=%ld", n, tot, nil, rc);
    if (doex) printf(" exotic=%ld undecided=%ld", ex, und); printf("\n");
    return 0;
}
