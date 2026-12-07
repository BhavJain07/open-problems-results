/* inc2.c -- tilings of an n x n square by exactly k pairwise incomparable
 * integer rectangles (CFG Problem C5(b)), by corner filling.
 *
 * The lowest, then leftmost, empty cell is the lower-left cell of its tile
 * (Georgiou, Lemma 3).  Every rectangle (w,h) anchored there that fits and
 * whose sorted pair (a,b), a <= b, is incomparable with all chosen pairs is
 * tried.  Incomparable means: (a < a' and b > b') or (a > a' and b < b').
 *
 * Sound pruning by tile count (exactly k tiles):  the chosen sorted pairs
 * form a staircase a_1 < ... < a_p, b_1 > ... > b_p.  Any further tile must
 * lie strictly inside one "gap" of the staircase:
 *   gap 0      : a < a_1,             b > b_1          (and b <= n)
 *   gap i      : a_i < a < a_{i+1},   b_{i+1} < b < b_i
 *   gap p      : a > a_p,             b < b_p          (and a <= b)
 * and the tiles inside one gap themselves form a staircase, so gap i holds at
 * most cap_i = min(#admissible a, #admissible b) further tiles.  Each tile in
 * gap i has area between lo_i and hi_i (the smallest/largest admissible
 * a*b with a <= b).  With r = k - p tiles still to place and free area R we
 * require   sum of the r smallest   <= R <=   sum of the r largest
 * over the multiset in which gap i contributes cap_i copies of lo_i (resp.
 * hi_i).  Both bounds are valid relaxations.
 *
 * Symmetry (-s): the tile of least sorted pair (lexicographic) among the
 * corner tiles is moved to the lower-left corner by a reflection, and then
 * transposed so that w <= h.  Imposed: first tile has w <= h; every later
 * tile that contains a corner cell has sorted pair lex-greater than the first.
 *
 * Usage: inc2 n k [-s] [-f] [-p maxprint]     (n <= 63)
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static int N, K, opt_sym = 0, opt_first = 0, maxprint = 3;
static uint64_t row[64], FULL;
static int ca[64], cb[64];          /* chosen sorted pairs, in placement order */
static int px[64], py[64], pw[64], ph[64];
static long long nodes = 0, nsol = 0;
static long long freearea;

static int incomparable_with_all(int a, int b, int p)
{
    for (int i = 0; i < p; i++) {
        int a2 = ca[i], b2 = cb[i];
        if (!((a < a2 && b > b2) || (a > a2 && b < b2))) return 0;
    }
    return 1;
}

static int cmpint(const void *x, const void *y)
{
    long long u = *(const long long *)x, v = *(const long long *)y;
    return (u > v) - (u < v);
}

/* bounds on the area achievable by exactly r more tiles; returns 0 if
   impossible to place r more tiles at all */
static int area_bounds(int p, int r, long long *lo, long long *hi)
{
    int sa[64], sb[64];
    /* sort chosen by a ascending (then b descending automatically) */
    for (int i = 0; i < p; i++) { sa[i] = ca[i]; sb[i] = cb[i]; }
    for (int i = 1; i < p; i++) {
        int x = sa[i], y = sb[i], j = i - 1;
        while (j >= 0 && sa[j] > x) { sa[j + 1] = sa[j]; sb[j + 1] = sb[j]; j--; }
        sa[j + 1] = x; sb[j + 1] = y;
    }
    long long los[256], his[256];
    int nl = 0;
    for (int g = 0; g <= p; g++) {
        int amin = (g == 0) ? 1 : sa[g - 1] + 1;
        int amax = (g == p) ? N : sa[g] - 1;
        int bmax = (g == 0) ? N : sb[g - 1] - 1;
        int bmin = (g == p) ? 1 : sb[g] + 1;
        if (amin > amax || bmin > bmax) continue;
        /* need a <= b: effective ranges */
        if (amin > bmax) continue;
        int amx = amax < bmax ? amax : bmax;
        int bmn = bmin > amin ? bmin : amin;
        int na = amx - amin + 1, nb = bmax - bmn + 1;
        if (na <= 0 || nb <= 0) continue;
        int cap = na < nb ? na : nb;
        long long l = (long long)amin * bmn;
        long long h = (long long)amx * bmax;
        if (cap > r) cap = r; /* only r copies can matter */
        for (int c = 0; c < cap && nl < 256; c++) { los[nl] = l; his[nl] = h; nl++; }
    }
    if (nl < r) return 0;
    qsort(los, nl, sizeof(long long), cmpint);
    qsort(his, nl, sizeof(long long), cmpint);
    long long s = 0, t = 0;
    for (int i = 0; i < r; i++) { s += los[i]; t += his[nl - 1 - i]; }
    *lo = s; *hi = t;
    return 1;
}

static int is_corner_tile(int x, int y, int w, int h)
{
    return (x == 0 || x + w == N) && (y == 0 || y + h == N);
}

static int lexless(int a, int b, int c, int d) { return a < c || (a == c && b < d); }

static void print_solution(int p)
{
    printf("SOLUTION n=%d k=%d #%lld: ", N, p, nsol);
    for (int i = 0; i < p; i++) printf("(%d,%d;%d,%d) ", px[i], py[i], pw[i], ph[i]);
    printf("| sorted:");
    for (int i = 0; i < p; i++) printf(" %dx%d", ca[i], cb[i]);
    printf("\n");
    fflush(stdout);
}

static int dfs(int y0, int p)
{
    int y = y0;
    while (y < N && row[y] == FULL) y++;
    if (y == N) {
        if (p == K) { nsol++; if (nsol <= maxprint) print_solution(p); return opt_first; }
        return 0;
    }
    int r = K - p;
    if (r <= 0) return 0;
    if (p > 0) {
        long long lo, hi;
        if (!area_bounds(p, r, &lo, &hi)) return 0;
        if (freearea < lo || freearea > hi) return 0;
    }
    int x = __builtin_ctzll(~row[y]);
    uint64_t rest = row[y] >> x;
    int maxw = (rest == 0) ? N - x : __builtin_ctzll(rest);
    if (maxw > N - x) maxw = N - x;
    for (int w = 1; w <= maxw; w++) {
        uint64_t m = ((w == 64) ? ~0ull : ((1ull << w) - 1)) << x;
        int h = 0;
        while (y + h < N && !(row[y + h] & m)) {
            h++;
            int a = w < h ? w : h, b = w < h ? h : w;
            if (a == N && b == N) continue;
            if (r == 1 && (long long)w * h != freearea) continue;
            if (!incomparable_with_all(a, b, p)) continue;
            if (opt_sym) {
                if (p == 0) { if (w > h) continue; }
                else if (is_corner_tile(x, y, w, h) && lexless(a, b, ca[0], cb[0])) continue;
            }
            nodes++;
            for (int j = 0; j < h; j++) row[y + j] |= m;
            ca[p] = a; cb[p] = b; px[p] = x; py[p] = y; pw[p] = w; ph[p] = h;
            freearea -= (long long)w * h;
            int stop = dfs(y, p + 1);
            freearea += (long long)w * h;
            for (int j = 0; j < h; j++) row[y + j] &= ~m;
            if (stop) return 1;
        }
    }
    return 0;
}

int main(int argc, char **argv)
{
    if (argc < 3) { fprintf(stderr, "usage: %s n k [-s] [-f] [-p maxprint]\n", argv[0]); return 2; }
    N = atoi(argv[1]); K = atoi(argv[2]);
    if (N < 1 || N > 63 || K < 2 || K > 60) { fprintf(stderr, "bad n or k\n"); return 2; }
    for (int i = 3; i < argc; i++) {
        if (!strcmp(argv[i], "-s")) opt_sym = 1;
        else if (!strcmp(argv[i], "-f")) opt_first = 1;
        else if (!strcmp(argv[i], "-p") && i + 1 < argc) maxprint = atoi(argv[++i]);
        else { fprintf(stderr, "bad option\n"); return 2; }
    }
    FULL = (1ull << N) - 1;
    memset(row, 0, sizeof(row));
    freearea = (long long)N * N;
    clock_t c0 = clock();
    dfs(0, 0);
    printf("RESULT2 n=%d k=%d sym=%d first=%d nodes=%lld tilings=%lld time=%.2fs -> %s\n", N, K, opt_sym,
           opt_first, nodes, nsol, (double)(clock() - c0) / CLOCKS_PER_SEC, nsol ? "YES" : "NO");
    return 0;
}
