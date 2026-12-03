/* lemmas.c -- direct computational check of the lemmas of the 3-nilpotent theory, for every semigroup
 * of order n (up to iso; library entries plus opposites of non-self-dual ones).
 *  L1 (detection): P(S) is 3-nilpotent  <=>  S is 3-nilpotent                      [all S]
 *  L2b: Ann(P(S)) = nonempty subsets of Ann(S)                                       [3-nil S]
 *  L2c: a singleton {b} is a product in P(S)  <=>  b in S^2                          [3-nil S]
 *  L2d: N_b(X) = {Y: XY={b}} equals the nonempty subsets of C_b(X) = {y : xy=b for all x in X};
 *       the C_b(X) (b in S^2) are pairwise disjoint                                  [3-nil S, all X, b]
 *  L3 : Sigma := {X not in Ann : sum_b log2(|N_b(X)|+1) = n = same on the right} equals the union of
 *       P([a]) over twin classes [a] (equal row and column) of non-annihilators a     [3-nil S]
 *  L4 (parity): for every product P with z in P, |P| >= 2, written P = X0 Y0 (first factorisation found),
 *       X = (X0 \ Ann S) u {z} has |N_P(X)| even and > 0                              [3-nil S, all such P]
 *  C5 : count S whose z-free products are all singletons ("row/column-monochromatic")  [3-nil S]
 */
#include "common.h"
int main(int argc, char **argv) {
    n = atoi(argv[1]); Q = (1 << n) - 1; char p[256]; long sz, sz2;
    snprintf(p, sizeof p, "%s/au_n%d.tables", argv[2], n); uint8_t *tab = load(p, &sz);
    snprintf(p, sizeof p, "%s/au_n%d.sd", argv[2], n); uint8_t *sd = load(p, &sz2);
    long N = sz / (n*n), tot = 0, nil3 = 0, f1 = 0, f2b = 0, f2c = 0, f2d = 0, f3 = 0, f4 = 0, w4 = 0, c5 = 0, c5b = 0;
    for (long k = 0; k < N; k++) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        set_table(tab + k*n*n, op); tot++; build_P();
        int s3 = is3nil();
        /* P(S) 3-nilpotent? all XYW equal */
        /* P(S)^3 is a singleton  <=>  v*W is the same for every product v in P(S)^2 and every W */
        static int isv[256]; memset(isv, 0, sizeof isv); for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) isv[PR[X][Y]] = 1;
        int c = PR[PR[1][1]][1], p3 = 1; for (int v = 1; v < 256 && p3; v++) if (isv[v]) for (int W = 1; W <= Q; W++) if (PR[v][W] != c) { p3 = 0; break; }
        if (p3 != s3) f1++;
        if (!s3) continue; nil3++;
        int z = zero_of(), Zm = 1 << z, Nm = 0;
        for (int x = 0; x < n; x++) { int ann = 1; for (int y = 0; y < n; y++) if (T[x][y] != z || T[y][x] != z) ann = 0; if (ann) Nm |= 1 << x; }
        for (int X = 1; X <= Q; X++) { int ann = 1; for (int Y = 1; Y <= Q; Y++) if (PR[X][Y] != Zm || PR[Y][X] != Zm) { ann = 0; break; } if (ann != ((X & ~Nm) == 0)) f2b++; }
        int S2 = 0; for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) S2 |= 1 << T[x][y];
        static int isprod[256]; memset(isprod, 0, sizeof isprod); for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) isprod[PR[X][Y]] = 1;
        for (int b = 0; b < n; b++) if (isprod[1 << b] != ((S2 >> b) & 1)) f2c++;
        int lam[128] = {0}, rho[128] = {0};
        for (int X = 1; X <= Q; X++) { int uni = 0, unir = 0;
            for (int b = 0; b < n; b++) if (S2 >> b & 1) {
                int C = 0, Cr = 0; for (int y = 0; y < n; y++) { int all = 1, allr = 1; for (int x = 0; x < n; x++) if (X >> x & 1) { if (T[x][y] != b) all = 0; if (T[y][x] != b) allr = 0; } if (all) C |= 1 << y; if (allr) Cr |= 1 << y; }
                for (int Y = 1; Y <= Q; Y++) { if ((PR[X][Y] == (1 << b)) != ((Y & ~C) == 0)) f2d++; if ((PR[Y][X] == (1 << b)) != ((Y & ~Cr) == 0)) f2d++; }
                if (uni & C) f2d++; if (unir & Cr) f2d++; uni |= C; unir |= Cr;
                int cl = 0, cr = 0; for (int Y = 1; Y <= Q; Y++) { cl += PR[X][Y] == (1 << b); cr += PR[Y][X] == (1 << b); }
                lam[X] += __builtin_ctz(cl + 1); rho[X] += __builtin_ctz(cr + 1);
            } }
        for (int X = 1; X <= Q; X++) {
            int inSig = (X & ~Nm) != 0 && lam[X] == n && rho[X] == n;
            /* X inside a twin class of a non-annihilator? */
            int a = __builtin_ctz(X), tw = !(Nm >> a & 1);
            for (int x = 0; x < n && tw; x++) if (X >> x & 1) for (int y = 0; y < n; y++) if (T[x][y] != T[a][y] || T[y][x] != T[y][a]) { tw = 0; break; }
            if (inSig != tw) f3++;
        }
        int mono = 1;
        for (int P = 1; P < 256; P++) if (isprod[P]) {
            if (!(P & Zm) && __builtin_popcount(P) > 1) mono = 0;
            if ((P & Zm) && __builtin_popcount(P) >= 2) {
                int X0 = 0, Y0 = 0; for (int X = 1; X <= Q && !X0; X++) for (int Y = 1; Y <= Q; Y++) if (PR[X][Y] == P) { X0 = X; Y0 = Y; break; }
                int Xw = (X0 & ~Nm) | Zm, cnt = 0; for (int Y = 1; Y <= Q; Y++) cnt += PR[Xw][Y] == P;
                w4++; if (cnt == 0 || (cnt & 1) || PR[Xw][Y0] != P) f4++;
            }
        }
        c5 += mono;
        /* C5 equivalent condition on S: each row and each column has at most one non-zero value */
        int rc = 1; for (int x = 0; x < n; x++) { int vr = -1, vc = -1; for (int y = 0; y < n; y++) { int a = T[x][y], b = T[y][x];
            if (a != z) { if (vr >= 0 && vr != a) rc = 0; vr = a; } if (b != z) { if (vc >= 0 && vc != b) rc = 0; vc = b; } } }
        if (rc != mono) c5b++;
    }
    printf("n=%d semigroups=%ld 3-nil=%ld | failures: L1=%ld L2b=%ld L2c=%ld L2d=%ld L3=%ld L4=%ld (witnesses tested %ld) C5-equivalence=%ld | C5 class size=%ld\n",
           n, tot, nil3, f1, f2b, f2c, f2d, f3, f4, w4, c5b, c5);
    return 0;
}
