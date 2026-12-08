/* compat.c -- count compatible orderings of F_q^n up to GL(n,q), directly
 * from the definition, by DFS with lazily-learnt per-dimension patterns.
 *
 * An order is built smallest-first.  For every proper nonzero subspace U the
 * sequence of its elements, read in the order, must have the same linear
 * relation pattern as every other subspace of the same dimension (pattern at
 * prefix length m: "new independent vector" or the coefficient vector of the
 * next element w.r.t. the greedy basis of the prefix).  Equal patterns <=>
 * the order-preserving bijection is linear.  The pattern for each dimension
 * is learnt from whichever subspace reaches a prefix length first.
 * Symmetry: GL(n,q) acts freely; canonical representative = greedy basis is
 * e_1..e_n.  #orders = |GL(n,q)| * #orbits.
 *
 * Usage: compat q n [repfile]     q in {2,3,4,5,7,8,9}
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int q, n, N;
static int fadd[16][16], fmul[16][16];
static int *vadd;      /* N*N */
static int *vsmul;     /* q*N */
static int nsub;
static int *subdim;    /* nsub */
static int **memb;     /* per vector: list of subspaces containing it */
static int *nmemb;
static int *coef;      /* nsub*N : code of v in span of prefix basis, -1 if not */
static int *cnt, *bsz, *qpow;
static int *pat;       /* (n+1)*N : pattern, -2 undefined, -1 independent */
static int *patlen;
static int *seq, *used;
static uint64_t total = 0;
static FILE *rep = NULL;

static void setup_field(void) {
    int p = 0, e = 0, poly = 0;
    switch (q) {
    case 2: case 3: case 5: case 7: case 11: case 13: p = q; e = 1; break;
    case 4: p = 2; e = 2; poly = 0x7; break;      /* x^2+x+1 */
    case 8: p = 2; e = 3; poly = 0xb; break;      /* x^3+x+1 */
    case 9: p = 3; e = 2; break;                  /* x^2+1 over F3 */
    default: fprintf(stderr, "bad q\n"); exit(1);
    }
    if (e == 1) {
        for (int a = 0; a < q; a++) for (int b = 0; b < q; b++) {
            fadd[a][b] = (a + b) % q; fmul[a][b] = (a * b) % q; }
    } else if (p == 2) {
        for (int a = 0; a < q; a++) for (int b = 0; b < q; b++) {
            fadd[a][b] = a ^ b;
            int r = 0, x = a, y = b;
            while (y) { if (y & 1) r ^= x; y >>= 1; x <<= 1; if (x & q) x ^= poly; }
            fmul[a][b] = r;
        }
    } else { /* F9 = F3[i], i^2=-1, element a = a0 + 3*a1 */
        for (int a = 0; a < 9; a++) for (int b = 0; b < 9; b++) {
            int a0 = a % 3, a1 = a / 3, b0 = b % 3, b1 = b / 3;
            fadd[a][b] = (a0 + b0) % 3 + 3 * ((a1 + b1) % 3);
            int c0 = ((a0 * b0 - a1 * b1) % 3 + 3) % 3, c1 = (a0 * b1 + a1 * b0) % 3;
            fmul[a][b] = c0 + 3 * c1;
        }
    }
}

static void digits(int x, int *d) { for (int i = 0; i < n; i++) { d[i] = x % q; x /= q; } }
static int undig(const int *d) { int x = 0; for (int i = n - 1; i >= 0; i--) x = x * q + d[i]; return x; }

static void setup_space(void) {
    N = 1; for (int i = 0; i < n; i++) N *= q;
    vadd = malloc(sizeof(int) * N * N); vsmul = malloc(sizeof(int) * q * N);
    int d1[16], d2[16], d3[16];
    for (int x = 0; x < N; x++) {
        digits(x, d1);
        for (int y = 0; y < N; y++) {
            digits(y, d2);
            for (int i = 0; i < n; i++) d3[i] = fadd[d1[i]][d2[i]];
            vadd[x * N + y] = undig(d3);
        }
        for (int c = 0; c < q; c++) {
            for (int i = 0; i < n; i++) d3[i] = fmul[c][d1[i]];
            vsmul[c * N + x] = undig(d3);
        }
    }
    /* enumerate subspaces of dim 1..n-1 as membership bitsets via closure */
    int cap = 1 << 16, maxw = (N + 63) / 64;
    uint64_t *sets = calloc((size_t)cap * maxw, 8);
    int *dims = malloc(sizeof(int) * cap);
    int ns = 0, lo = 0;
    /* dimension 0 start */
    uint64_t *cur = calloc(maxw, 8); cur[0] = 1;
    memcpy(sets, cur, 8 * maxw); dims[0] = 0; ns = 1;
    for (int k = 1; k < n; k++) {
        int hi = ns;
        for (int s = lo; s < hi; s++) {
            for (int v = 1; v < N; v++) {
                if (sets[(size_t)s * maxw + v / 64] >> (v % 64) & 1) continue;
                memset(cur, 0, 8 * maxw);
                for (int x = 0; x < N; x++) if (sets[(size_t)s * maxw + x / 64] >> (x % 64) & 1)
                    for (int c = 0; c < q; c++) { int z = vadd[x * N + vsmul[c * N + v]]; cur[z / 64] |= 1ULL << (z % 64); }
                int dup = 0;
                for (int t = hi; t < ns && !dup; t++) if (!memcmp(cur, sets + (size_t)t * maxw, 8 * maxw)) dup = 1;
                if (!dup) { if (ns >= cap) { fprintf(stderr, "cap\n"); exit(1); }
                    memcpy(sets + (size_t)ns * maxw, cur, 8 * maxw); dims[ns++] = k; }
            }
        }
        lo = hi;
    }
    /* drop the zero subspace (index 0) */
    nsub = ns - 1;
    subdim = malloc(sizeof(int) * nsub);
    nmemb = calloc(N, sizeof(int)); memb = malloc(sizeof(int *) * N);
    for (int v = 0; v < N; v++) memb[v] = malloc(sizeof(int) * nsub);
    for (int s = 1; s < ns; s++) {
        subdim[s - 1] = dims[s];
        for (int v = 0; v < N; v++) if (sets[(size_t)s * maxw + v / 64] >> (v % 64) & 1) memb[v][nmemb[v]++] = s - 1;
    }
    free(sets); free(dims); free(cur);
    coef = malloc(sizeof(int) * (size_t)nsub * N);
    for (size_t i = 0; i < (size_t)nsub * N; i++) coef[i] = -1;
    for (int s = 0; s < nsub; s++) coef[(size_t)s * N + 0] = 0;
    cnt = calloc(nsub, sizeof(int)); bsz = calloc(nsub, sizeof(int));
    qpow = malloc(sizeof(int) * (n + 1)); qpow[0] = 1; for (int i = 1; i <= n; i++) qpow[i] = qpow[i - 1] * q;
    pat = malloc(sizeof(int) * (n + 1) * N); for (int i = 0; i < (n + 1) * N; i++) pat[i] = -2;
    patlen = calloc(n + 1, sizeof(int));
    seq = malloc(sizeof(int) * N); used = calloc(N, sizeof(int));
    fprintf(stderr, "q=%d n=%d N=%d proper subspaces=%d\n", q, n, N, nsub);
}

static void add_basis(int s, int y) {
    int *c = coef + (size_t)s * N, b = bsz[s];
    for (int v = 0; v < N; v++) if (c[v] >= 0 && c[v] < qpow[b])
        for (int a = 1; a < q; a++) c[vadd[v * N + vsmul[a * N + y]]] = c[v] + a * qpow[b];
    bsz[s]++;
}
static void del_basis(int s) {
    int *c = coef + (size_t)s * N; int b = --bsz[s];
    for (int v = 0; v < N; v++) if (c[v] >= qpow[b]) c[v] = -1;
}

static void rec(int depth, int gdim) {
    if (depth == N) {
        total++;
        if (rep) { for (int i = 0; i < N; i++) fprintf(rep, "%d ", seq[i]); fputc('\n', rep); }
        return;
    }
    int lim = qpow[gdim];
    for (int y = 0; y <= lim && y < N; y++) {
        if (y == lim) { if (gdim == n) break; }   /* y = e_{gdim+1} = q^gdim */
        else if (used[y]) continue;
        /* check all subspaces containing y */
        int *ms = memb[y], nm = nmemb[y], ok = 1, i;
        int learnt[64]; int nl = 0;  /* dims learnt at this step */
        for (i = 0; i < nm; i++) {
            int s = ms[i], k = subdim[s], m = cnt[s];
            int code = coef[(size_t)s * N + y];
            int *pk = pat + k * N;
            if (pk[m] == -2) { pk[m] = code; learnt[nl++] = k * N + m; }
            else if (pk[m] != code) { ok = 0; break; }
        }
        if (ok) {
            for (i = 0; i < nm; i++) {
                int s = ms[i];
                if (coef[(size_t)s * N + y] < 0) add_basis(s, y);
                cnt[s]++;
            }
            used[y] = 1; seq[depth] = y;
            rec(depth + 1, y == lim ? gdim + 1 : gdim);
            used[y] = 0;
            for (i = nm - 1; i >= 0; i--) {
                int s = ms[i];
                cnt[s]--;
                /* y was added as basis iff the pattern says independent */
                if (pat[subdim[s] * N + cnt[s]] == -1) del_basis(s);
            }
        }
        for (int j = 0; j < nl; j++) pat[learnt[j]] = -2;
    }
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage\n"); return 1; }
    q = atoi(argv[1]); n = atoi(argv[2]);
    if (argc > 3) rep = fopen(argv[3], "w");
    setup_field(); setup_space();
    rec(0, 0);
    /* |GL| as long double for display */
    long double gl = 1; for (int i = 0; i < n; i++) gl *= (long double)(qpow[n] - qpow[i]);
    printf("q=%d n=%d orbits=%llu orders=%.0Lf\n", q, n, (unsigned long long)total, gl * (long double)total);
    if (rep) fclose(rep);
    return 0;
}
