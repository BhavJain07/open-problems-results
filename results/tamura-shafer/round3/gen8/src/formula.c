/* formula.c -- exact counts of 3-nilpotent semigroups, per stratum, two independent ways.
 *
 * (1) Distler & Mitchell, "The number of nilpotent semigroups of degree 3", Electron. J. Combin.
 *     19(2) (2012) #P51 (arXiv:1201.3529), Theorem 2.2 (N(p,q), up to isomorphism) and Theorem 2.3
 *     (L(p,q), up to isomorphism or anti-isomorphism), implemented exactly as printed (partitions j of
 *     q-1 = cycle type of tau on the non-zero values, k of p-q = cycle type of sigma on the generators).
 *     N(p,q) = number of orbits of ALL maps [p-q]^2 -> [q] (value 0 fixed) under Sym(p-q) x Sym(q-1).
 * (2) Direct Burnside: for one explicit permutation pair (sigma,tau) per cycle-type pair, the orbits of
 *     (x,y) -> (sigma x, sigma y) [resp. (x,y) -> (sigma y, sigma x)] on [m]^2 are traced explicitly and
 *     tau^L is applied explicitly to count fixed values.  No gcd/lcm closed forms are used.
 * Exact arithmetic: unsigned __int128 (enough for n <= 10); every division is checked to be exact.
 *
 * Derived counts:  allX(m,k)  = orbits of all maps [m]^2 -> {0..k-1}          (X = iso or anti)
 *                  surjX(m,k) = allX(m,k) - allX(m,k-1)   (every non-zero value used; surj(m,1) = 1)
 *                  strX(a,s)  = surjX(a,s) - surjX(a-1,s) (additionally no all-zero row+column)
 * strX(a,s) is the number of 3-nilpotent semigroups with a non-annihilators and |S^2| = s, at every
 * order n >= a+s (pad with n-a-s isolated annihilators).  Total (non-null) at order n:
 *   sum_{s>=2} surjX(n-s, s) = sum_{s>=2} sum_{a<=n-s} strX(a,s).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned __int128 u128;
typedef __int128 i128;

static void pr(i128 v) { char b[64]; int i = 63; b[i] = 0; int neg = v < 0; u128 u = neg ? -v : v;
    do { b[--i] = '0' + (int)(u % 10); u /= 10; } while (u); if (neg) b[--i] = '-'; fputs(b + i, stdout); }
static void prs(i128 v, int w) { char b[64]; int i = 63; b[i] = 0; int neg = v < 0; u128 u = neg ? -v : v;
    do { b[--i] = '0' + (int)(u % 10); u /= 10; } while (u); if (neg) b[--i] = '-'; printf("%*s", w, b + i); }
static u128 ipow(u128 b, long e) { u128 r = 1; while (e-- > 0) r *= b; return r; }
static int gcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }
static int lcm(int a, int b) { return a / gcd(a, b) * b; }
static u128 fact(int n) { u128 r = 1; for (int i = 2; i <= n; i++) r *= i; return r; }

/* partitions of n as multiplicity vectors mult[1..n] */
#define MAXP 4096
static int np; static int parts[MAXP][12];
static void genp(int n, int maxpart, int *m) {
    if (n == 0) { memcpy(parts[np++], m, sizeof(int) * 12); return; }
    for (int i = (maxpart < n ? maxpart : n); i >= 1; i--) { m[i]++; genp(n - i, i, m); m[i]--; }
}
static int get_parts(int n, int out[][12]) { int m[12] = {0}; np = 0; genp(n, n, m); memcpy(out, parts, sizeof(int) * 12 * np); return np; }
static u128 zee(const int *mult, int n) { u128 r = 1; for (int i = 1; i <= n; i++) r *= fact(mult[i]) * ipow(i, mult[i]); return r; }
static u128 fixv(const int *j, int nv, int L) { u128 r = 1; for (int d = 1; d <= nv; d++) if (L % d == 0) r += (u128)d * j[d]; return r; }

/* ---------- (1) Distler-Mitchell as printed ---------- */
static int PJ[MAXP][12], PK[MAXP][12];
/* returns numerator sum with common denominator (q-1)!(p-q)!; result exact */
static u128 DM_N(int p, int q) {          /* 1 <= q < p */
    int g = p - q, v = q - 1;
    int nj = get_parts(v, PJ), nk = get_parts(g, PK);
    u128 num = 0, den = fact(v) * fact(g);
    for (int a = 0; a < nj; a++) for (int b = 0; b < nk; b++) {
        int *j = PJ[a], *k = PK[b];
        u128 term = 1;
        for (int x = 1; x <= g; x++) for (int y = 1; y <= g; y++) if (k[x] && k[y])
            term *= ipow(fixv(j, v, lcm(x, y)), (long)k[x] * k[y] * gcd(x, y));
        num += term * (den / (zee(j, v) * zee(k, g)));
    }
    if (num % den) { printf("DM_N not exact!\n"); exit(1); }
    return num / den;
}
static u128 DM_L(int p, int q) {
    int g = p - q, v = q - 1;
    int nj = get_parts(v, PJ), nk = get_parts(g, PK);
    u128 num = 0, den = fact(v) * fact(g);
    for (int a = 0; a < nj; a++) for (int b = 0; b < nk; b++) {
        int *j = PJ[a], *k = PK[b];
        u128 term = 1;
        for (int x = 1; x <= g; x++) {
            if (!k[x]) continue;
            u128 qa;
            if (x % 2 == 1) qa = fixv(j, v, x) * ipow(fixv(j, v, 2 * x), (x - 1) / 2);
            else if (x % 4 == 0) qa = ipow(fixv(j, v, x), x);
            else qa = ipow(fixv(j, v, x / 2), 2) * ipow(fixv(j, v, x), x - 1);
            /* p_{a,a} = fix(lcm(2,a))^(a^2/lcm(2,a)) may be a half-integer power (a odd); the printed
             * exponent k_a^2 - k_a is even, so combine the exponents before evaluating */
            long eaa = ((long)k[x] * k[x] - k[x]) * x * x;
            if (eaa % lcm(2, x)) { printf("p_aa exponent not integral\n"); exit(1); }
            term *= ipow(qa, k[x]) * ipow(fixv(j, v, lcm(2, x)), eaa / lcm(2, x));
            for (int y = 1; y < x; y++) if (k[y]) {
                int L = lcm(2, lcm(x, y));
                long eab = 2L * k[x] * k[y] * x * y;          /* p_{a,b}^(2 k_a k_b) */
                if (eab % L) { printf("p_ab exponent not integral\n"); exit(1); }
                term *= ipow(fixv(j, v, L), eab / L);
            }
        }
        num += term * (den / (zee(j, v) * zee(k, g)));
    }
    if (num % den) { printf("DM_L not exact!\n"); exit(1); }
    u128 twisted = num / den;            /* = (1/|G|) sum fix(g t) */
    u128 tot = DM_N(p, q) + twisted;
    if (tot % 2) { printf("DM_L odd!\n"); exit(1); }
    return tot / 2;
}

/* ---------- (2) direct Burnside by explicit permutations ---------- */
static void perm_of_type(const int *mult, int n, int off, int *perm) { /* cycles on off..off+n-1 */
    int pos = off;
    for (int len = 1; len <= n; len++) for (int c = 0; c < mult[len]; c++) {
        for (int i = 0; i < len; i++) perm[pos + i] = pos + (i + 1) % len;
        pos += len;
    }
}
static u128 direct_all(int m, int k, int twist) {   /* orbits of all maps [m]^2 -> {0..k-1} */
    static int PA[MAXP][12], PB[MAXP][12];
    int na = get_parts(m, PA), nb = get_parts(k - 1, PB);
    u128 num = 0, den = fact(m) * fact(k - 1) * (twist ? 2 : 1);
    for (int a = 0; a < na; a++) for (int b = 0; b < nb; b++) {
        int sg[12], tau[12]; perm_of_type(PA[a], m, 0, sg);
        tau[0] = 0; perm_of_type(PB[b], k - 1, 1, tau);
        u128 cls = (fact(m) / zee(PA[a], m)) * (fact(k - 1) / zee(PB[b], k - 1));
        for (int t = 0; t <= twist; t++) {
            int seen[128] = {0}; u128 fx = 1;
            for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) {
                if (seen[x * m + y]) continue;
                int len = 0, cx = x, cy = y;
                do { seen[cx * m + cy] = 1; len++;
                     int nx = t ? sg[cy] : sg[cx], ny = t ? sg[cx] : sg[cy]; cx = nx; cy = ny; } while (cx != x || cy != y);
                int cnt = 0;   /* values v with tau^len v = v */
                for (int v = 0; v < k; v++) { int w = v; for (int i = 0; i < len; i++) w = tau[w]; if (w == v) cnt++; }
                fx *= cnt;
            }
            num += cls * fx;
        }
    }
    if (num % den) { printf("direct not exact!\n"); exit(1); }
    return num / den;
}

#define MX 11
static u128 allI[MX][MX], allA[MX][MX];
static i128 surj(u128 t[MX][MX], int m, int k) { if (m == 0) return k == 1; if (k == 1) return 1; return (i128)t[m][k] - (i128)t[m][k - 1]; }
static i128 strat(u128 t[MX][MX], int a, int s) { return surj(t, a, s) - surj(t, a - 1, s); }

int main(void) {
    int NMAX = 10, bad = 0;
    /* all(m,k): m generators, k values incl. zero, m+k <= NMAX */
    for (int m = 1; m < NMAX; m++) for (int k = 1; m + k <= NMAX; k++) {
        u128 dI = direct_all(m, k, 0), dA = direct_all(m, k, 1);
        u128 fI = DM_N(m + k, k), fA = DM_L(m + k, k);
        if (dI != fI || dA != fA) { printf("MISMATCH m=%d k=%d\n", m, k); bad = 1; }
        allI[m][k] = dI; allA[m][k] = dA;
    }
    printf("Check: Distler-Mitchell N(p,q), L(p,q) == direct Burnside for all m+k <= %d: %s\n\n", NMAX, bad ? "FAIL" : "OK");
    /* totals */
    const char *A383885[] = {"0","0","1","9","118","4671","1199989","3661522792","105931872028455","24834563582168716305"};
    const char *A383886[] = {"0","0","1","8","84","2660","609797","1831687022","52966239062973","12417282095522918811"};
    const char *SD[] = {"","","1","7","50","649","19605","1851252","606097491","608877121317"};   /* D-M Table 5 */
    printf("Totals (non-null 3-nilpotent), order n:  iso  [A383885]   iso+anti  [A383886]   self-dual iso [D-M Table 5]\n");
    for (int n = 3; n <= NMAX; n++) {
        i128 I = 0, X = 0;
        for (int s = 2; s <= n - 1; s++) { I += surj(allI, n - s, s); X += surj(allA, n - s, s); }
        i128 sd = 2 * X - I;
        char b1[64], b2[64], b3[64];
        { u128 u = I; int i = 63; b1[i] = 0; do { b1[--i] = '0' + (int)(u % 10); u /= 10; } while (u); memmove(b1, b1 + i, 64 - i); }
        { u128 u = X; int i = 63; b2[i] = 0; do { b2[--i] = '0' + (int)(u % 10); u /= 10; } while (u); memmove(b2, b2 + i, 64 - i); }
        { u128 u = sd; int i = 63; b3[i] = 0; do { b3[--i] = '0' + (int)(u % 10); u /= 10; } while (u); memmove(b3, b3 + i, 64 - i); }
        int ok = !strcmp(b1, A383885[n - 1]) && !strcmp(b2, A383886[n - 1]) && !strcmp(b3, SD[n - 1]);
        printf("  n=%2d  %s  %s  %s   %s\n", n, b1, b2, b3, ok ? "MATCH" : "MISMATCH");
        if (!ok) bad = 1;
    }
    printf("\nStrata (a = #non-annihilators, s = |S^2|); count at every order n >= a+s.\n");
    printf("  a  s %22s %22s %16s\n", "iso", "iso+anti", "self-dual(iso)");
    for (int s = 2; s <= 8; s++) for (int a = 1; a + s <= 8; a++) {
        i128 I = strat(allI, a, s), X = strat(allA, a, s);
        if (!I && !X) continue;
        printf("  %d  %d ", a, s); prs(I, 22); prs(X, 22); prs(2 * X - I, 16); printf("\n");
    }
    printf("\nOrder 8 by (a, |N| = 8-a, s):\n");
    i128 T8I = 0, T8A = 0;
    for (int s = 2; s <= 7; s++) for (int a = 1; a + s <= 8; a++) {
        i128 I = strat(allI, a, s), X = strat(allA, a, s); if (!I) continue;
        T8I += I; T8A += X;
        printf("  (%d,%d,%d) iso ", a, 8 - a, s); prs(I, 12); printf("  iso+anti "); prs(X, 12); printf("\n");
    }
    printf("  sum iso "); pr(T8I); printf("  sum iso+anti "); pr(T8A); printf("\n");
    printf("\n%s\n", bad ? "SOME CHECK FAILED" : "ALL CHECKS PASSED");
    return bad;
}
