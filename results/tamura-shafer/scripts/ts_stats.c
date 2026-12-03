/* ts_stats.c -- class statistics of the semigroups of order n up to isomorphism
 * (library entries plus opposites of the non-self-dual ones; self-duality read from
 * ts_main's <prefix>_selfdual.bin).  Counts 3-nilpotent, nilpotent, monoids,
 * regular, bands, commutative, and semigroups in none of the classes known to be
 * globally determined (monoid, completely regular, inverse) -- groups, Clifford,
 * semilattices, completely simple and rectangular groups are completely regular.
 * Usage: ts_stats <tables.bin> <n> <selfdual.bin>
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static int n;
static int mul(const uint8_t *t, int op, int x, int y) { return op ? t[y*n+x] : t[x*n+y]; }
int main(int argc, char **argv) {
    n = atoi(argv[2]);
    FILE *f = fopen(argv[1], "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f);
    int N = sz / (n*n); uint8_t *T = malloc(sz); if (fread(T, 1, sz, f) != (size_t)sz) return 1; fclose(f);
    uint8_t *sd = malloc(N); f = fopen(argv[3], "rb"); if (fread(sd, 1, N, f) != (size_t)N) return 1; fclose(f);
    long tot = 0, nil3 = 0, nil = 0, mon = 0, creg = 0, inv = 0, uncovered = 0, comm = 0, band = 0;
    for (int k = 0; k < N; k++) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        const uint8_t *t = T + (size_t)k*n*n; tot++;
        /* 3-nilpotent: xyz constant */
        int c = mul(t, op, mul(t, op, 0, 0), 0), is3 = 1;
        for (int x = 0; x < n && is3; x++) for (int y = 0; y < n && is3; y++) for (int z = 0; z < n; z++)
            if (mul(t, op, mul(t, op, x, y), z) != c) { is3 = 0; break; }
        nil3 += is3;
        /* nilpotent: has zero and S^n = {0} -- equivalently every product of n elements is the zero */
        int zero = -1;
        for (int z = 0; z < n; z++) { int ok = 1; for (int x = 0; x < n; x++) if (mul(t,op,z,x) != z || mul(t,op,x,z) != z) ok = 0; if (ok) zero = z; }
        if (zero >= 0) {
            /* S^k as a set; iterate */
            int cur = (1 << n) - 1;
            for (int it = 0; it < n; it++) { int nx = 0; for (int a = 0; a < n; a++) if (cur >> a & 1) for (int b = 0; b < n; b++) nx |= 1 << mul(t,op,a,b); cur = nx; }
            nil += (cur == (1 << zero));
        }
        int isMon = 0;
        for (int e = 0; e < n; e++) { int ok = 1; for (int x = 0; x < n; x++) if (mul(t,op,e,x) != x || mul(t,op,x,e) != x) ok = 0; if (ok) isMon = 1; }
        mon += isMon;
        /* completely regular: every x lies in a subgroup <=> x = x y x with xy = yx for some y */
        int cr = 1;
        for (int x = 0; x < n && cr; x++) { int ok = 0; for (int y = 0; y < n; y++) if (mul(t,op,mul(t,op,x,y),x) == x && mul(t,op,x,y) == mul(t,op,y,x)) ok = 1; if (!ok) cr = 0; }
        creg += cr;
        /* inverse: regular and idempotents commute */
        int reg = 1; for (int x = 0; x < n && reg; x++) { int ok = 0; for (int y = 0; y < n; y++) if (mul(t,op,mul(t,op,x,y),x) == x) ok = 1; if (!ok) reg = 0; }
        int ic = 1; for (int e = 0; e < n; e++) if (mul(t,op,e,e) == e) for (int g = 0; g < n; g++) if (mul(t,op,g,g) == g && mul(t,op,e,g) != mul(t,op,g,e)) ic = 0;
        int isInv = reg && ic; inv += isInv;
        int cm = 1; for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) if (mul(t,op,x,y) != mul(t,op,y,x)) cm = 0;
        comm += cm;
        int bd = 1; for (int x = 0; x < n; x++) if (mul(t,op,x,x) != x) bd = 0;
        band += bd;
        if (!isMon && !cr && !isInv) uncovered++;
    }
    printf("n=%d total=%ld 3-nilpotent=%ld nilpotent=%ld monoids=%ld completely_regular=%ld inverse=%ld bands=%ld commutative=%ld not_monoid_CR_or_inverse=%ld\n",
           n, tot, nil3, nil, mon, creg, inv, band, comm, uncovered);
    return 0;
}
