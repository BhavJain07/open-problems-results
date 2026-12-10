/* Exhaustive search: does a k=3 Latin hypercube design on {0..n-1}^3 with minimum pairwise
 * distance >= D exist?  (metric: 0 = squared L2, 1 = L1, 2 = L-infinity)
 *
 * usage: dfs n D [metric] [part nparts] [--all] [--nosym]
 *
 * Point of row x (first coordinate) is (x, y_x, z_x).  Rows are filled in order 0..n-1.
 * forb[x][y] = bitmask of z values that are forbidden for row x at second coordinate y,
 * because (x,y,z) would be at distance < D from an already placed point.
 *
 * Symmetry breaking (proved in RESULT.md, "Soundness of the exhaustive search"):
 *   fold(c) = min(c, n-1-c);  key(u,v) = (min(fold u,fold v), max(fold u,fold v)) lexicographic.
 *   For each of the 6 faces (axis i, side s) the unique "face point" has coordinate i equal to
 *   s*(n-1); its face key is key of its other two coordinates.
 *   Canonical representative: the face x=0 has the minimum face key, and its point (0,y0,z0)
 *   has y0 <= z0 <= floor((n-1)/2).  Every orbit of the hyperoctahedral group B3 (order 48)
 *   contains such a design, so searching only these is exhaustive.
 *   Implementation: row 0 restricted as above; then for each other face, points whose face key
 *   is < key0 are pre-forbidden.
 *
 * Work is split by the row-0 choice (index mod nparts == part) for parallel runs.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 32
typedef uint32_t u32;
static int n, D, metric, R, W;            /* W = max dx that can still give dist < D */
static u32 FULL;
static u32 forb[MAXN][MAXN];
static int py[MAXN], pz[MAXN];
static u32 usedY, usedZ;
static long long nodes, sols;
static int allsols = 0, nosym = 0;
/* ball[dx][dy] = half-width in z of the forbidden interval, or -1 if none */
static int ball[MAXN][MAXN];

static int distf(int a, int b, int c) {
    if (metric == 0) return a*a + b*b + c*c;
    if (metric == 1) return a + b + c;
    int m = a; if (b > m) m = b; if (c > m) m = c; return m;
}

static inline u32 interval(int lo, int hi) {   /* bits lo..hi clipped to 0..n-1 */
    if (lo < 0) lo = 0; if (hi > n-1) hi = n-1; if (lo > hi) return 0;
    u32 m = (hi == 31) ? 0xFFFFFFFFu : ((1u << (hi+1)) - 1);
    return m & ~((1u << lo) - 1);
}

static void report(void) {
    sols++;
    printf("SOLUTION\n");
    for (int x = 0; x < n; x++) printf("%d %d %d\n", x, py[x], pz[x]);
    fflush(stdout);
}

static int search(int x) {
    nodes++;
    if (x == n) { report(); return !allsols; }
    u32 fy = FULL & ~usedY;
    while (fy) {
        int y = __builtin_ctz(fy); fy &= fy - 1;
        u32 fz = FULL & ~usedZ & ~forb[x][y];
        while (fz) {
            int z = __builtin_ctz(fz); fz &= fz - 1;
            /* place (x,y,z): update forbidden sets of rows x+1..x+W */
            int top = x + W; if (top > n-1) top = n-1;
            u32 save[MAXN][MAXN];
            int ok = 1;
            usedY |= 1u << y; usedZ |= 1u << z; py[x] = y; pz[x] = z;
            for (int r = x+1; r <= top; r++) {
                memcpy(save[r], forb[r], sizeof(u32)*n);
                int dx = r - x;
                for (int dy = 0; dy < n; dy++) {
                    int h = ball[dx][dy]; if (h < 0) break;
                    u32 m = interval(z-h, z+h);
                    if (y-dy >= 0) forb[r][y-dy] |= m;
                    if (dy && y+dy < n) forb[r][y+dy] |= m;
                }
            }
            /* forward check: every window row still has a candidate */
            for (int r = x+1; r <= top && ok; r++) {
                u32 fy2 = FULL & ~usedY, any = 0;
                while (fy2 && !any) { int yy = __builtin_ctz(fy2); fy2 &= fy2-1; any = FULL & ~usedZ & ~forb[r][yy]; }
                if (!any) ok = 0;
            }
            /* near the end: every free y must be placeable in some remaining row */
            if (ok && top == n-1) {
                u32 fy2 = FULL & ~usedY;
                while (fy2 && ok) {
                    int yy = __builtin_ctz(fy2); fy2 &= fy2-1; u32 any = 0;
                    for (int r = x+1; r <= n-1 && !any; r++) any = FULL & ~usedZ & ~forb[r][yy];
                    if (!any) ok = 0;
                }
            }
            if (ok && search(x+1)) return 1;
            for (int r = x+1; r <= top; r++) memcpy(forb[r], save[r], sizeof(u32)*n);
            usedY &= ~(1u << y); usedZ &= ~(1u << z);
        }
    }
    return 0;
}

static int fold(int c) { return c < R - c ? c : R - c; }
static int keyv(int u, int v) { int a = fold(u), b = fold(v); return a < b ? a*MAXN + b : b*MAXN + a; }

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: dfs n D [metric] [part nparts] [--all] [--nosym]\n"); return 2; }
    n = atoi(argv[1]); D = atoi(argv[2]); metric = 0; int part = 0, nparts = 1, ai = 3;
    if (argc > ai && argv[ai][0] != '-') metric = atoi(argv[ai++]);
    if (argc > ai+1 && argv[ai][0] != '-') { part = atoi(argv[ai]); nparts = atoi(argv[ai+1]); ai += 2; }
    for (; ai < argc; ai++) { if (!strcmp(argv[ai], "--all")) allsols = 1; if (!strcmp(argv[ai], "--nosym")) nosym = 1; }
    if (n < 2 || n > MAXN) return 2;
    R = n - 1; FULL = (n == 32) ? 0xFFFFFFFFu : ((1u << n) - 1);
    W = 0;
    for (int dx = 1; dx < n; dx++) {
        for (int dy = 0; dy < n; dy++) {
            int h = -1;
            for (int dz = 0; dz < n; dz++) if (distf(dx, dy, dz) < D) h = dz;
            ball[dx][dy] = h;
            if (h >= 0) { if (dx > W) W = dx; }
        }
        /* ball[dx][.] is non-increasing in dy for all three metrics, so break on -1 is valid */
    }
    int idx = 0;
    for (int y0 = 0; y0 < n; y0++) for (int z0 = 0; z0 < n; z0++) {
        if (!nosym && !(y0 <= z0 && z0 <= R/2)) continue;
        if (idx++ % nparts != part) continue;
        int key0 = y0*MAXN + z0;
        memset(forb, 0, sizeof forb);
        if (!nosym) {
            for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) for (int z = 0; z < n; z++) {
                int bad = 0;
                if (x == R && keyv(y, z) < key0) bad = 1;
                if ((y == 0 || y == R) && keyv(x, z) < key0) bad = 1;
                if ((z == 0 || z == R) && keyv(x, y) < key0) bad = 1;
                if (bad && x > 0) forb[x][y] |= 1u << z;
            }
        }
        forb[0][y0] = FULL & ~(1u << z0);
        for (int y = 0; y < n; y++) if (y != y0) forb[0][y] = FULL;
        long long n0 = nodes, s0 = sols;
        int stop = search(0);
        fprintf(stderr, "root %d %d nodes=%lld sols=%lld\n", y0, z0, nodes - n0, sols - s0);
        if (stop) { printf("RESULT FOUND n=%d D=%d metric=%d\n", n, D, metric); return 0; }
    }
    printf("RESULT %s n=%d D=%d metric=%d part=%d/%d nodes=%lld sols=%lld\n",
           sols ? "FOUND" : "NONE", n, D, metric, part, nparts, nodes, sols);
    return 0;
}
