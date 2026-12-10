/* Independent cross-check of dfs.c (written separately, shares no code or data structures).
 * Decides whether a 3-D LHD on {0..n-1} with min pairwise distance >= D exists.
 * usage: dfs2 n D [metric 0=sqL2 1=L1 2=Linf] [part nparts] [--facekey]
 *   (--facekey: use the full-group face-key canonical form instead of the reflection breaking;
 *    implemented here independently as a check at placement time)
 *
 * Differences from dfs.c:
 *  - symmetry breaking uses only the 8 reflections (no axis permutations):
 *      y_0 < y_R,  z_0 < z_R,  y_0 + y_R <= R          (R = n-1)
 *    Sound: reflect axis 2 if y_0 > y_R, reflect axis 3 if z_0 > z_R (y_0 != y_R, z_0 != z_R
 *    since columns are permutations); if then y_0 + y_R > R apply the central inversion
 *    (all three reflections), which swaps rows 0 and R and replaces each coordinate c by R-c:
 *    new y_0 = R - y_R < new y_R = R - y_0, same for z, and new y_0 + y_R = 2R - (y_0+y_R) < R.
 *    (The last row is filled last, so this breaking acts only at the leaves plus y_0 < R/2.)
 *  - a cell (x,y,z) is blocked by a COUNTER cnt[x][y][z] = number of placed points at distance
 *    < D, computed by explicit distance evaluation (no precomputed balls / bitmasks);
 *  - forward check: every not-yet-filled row must still contain a cell with free y, free z
 *    and cnt == 0 (all remaining rows are scanned, not just a window).
 */
#include <stdio.h>
#include <stdlib.h>

#define M 24
static int n, D, metric, R;
static int Y[M], Z[M], usedy[M], usedz[M];
static unsigned char cnt[M][M][M];
static long long nodes;

static int dist(int a, int b, int c) {
    a = abs(a); b = abs(b); c = abs(c);
    if (metric == 0) return a*a + b*b + c*c;
    if (metric == 1) return a + b + c;
    int m = a > b ? a : b; return m > c ? m : c;
}

static void markcol(int u, int v, int dx, int dy, int z, int s) {
    for (int w = z; w < n && dist(dx, dy, w-z) < D; w++) cnt[u][v][w] += s;
    for (int w = z-1; w >= 0 && dist(dx, dy, w-z) < D; w--) cnt[u][v][w] += s;
}
static void mark(int x, int y, int z, int s) {     /* s = +1 place, -1 remove */
    for (int u = x+1; u < n && dist(u-x, 0, 0) < D; u++) {   /* distance grows with |dx| */
        for (int v = y; v < n && dist(u-x, v-y, 0) < D; v++) markcol(u, v, u-x, v-y, z, s);
        for (int v = y-1; v >= 0 && dist(u-x, v-y, 0) < D; v--) markcol(u, v, u-x, v-y, z, s);
    }
}

static int rowok(int x) {
    for (int y = 0; y < n; y++) if (!usedy[y])
        for (int z = 0; z < n; z++) if (!usedz[z] && !cnt[x][y][z]) return 1;
    return 0;
}

/* --facekey mode: canonical form under the full group B3 (see RESULT.md).  Folded key of a
 * coordinate pair = sorted (min(c,R-c)) pair, compared lexicographically, encoded as a*100+b. */
static int fk = 0;
static int fold(int c) { return c <= R - c ? c : R - c; }
static int pkey(int a, int b) { a = fold(a); b = fold(b); return a <= b ? 100*a + b : 100*b + a; }
static int facekey_ok(int x, int y, int z) {
    int k0 = 100*Y[0] + Z[0];                 /* row 0 is (0, y0, z0) with y0 <= z0 <= R/2 */
    if (x == R && pkey(y, z) < k0) return 0;
    if (y == 0 || y == R) { if (pkey(x, z) < k0) return 0; }
    if (z == 0 || z == R) { if (pkey(x, y) < k0) return 0; }
    return 1;
}

static int rec(int x) {
    nodes++;
    if (x == n) {
        printf("SOLUTION\n");
        for (int i = 0; i < n; i++) printf("%d %d %d\n", i, Y[i], Z[i]);
        return 1;
    }
    for (int y = 0; y < n; y++) {
        if (usedy[y]) continue;
        for (int z = 0; z < n; z++) {
            if (usedz[z] || cnt[x][y][z]) continue;
            if (fk && !facekey_ok(x, y, z)) continue;
            if (!fk && x == R && !(Y[0] < y && Z[0] < z && Y[0] + y <= R)) continue;
            Y[x] = y; Z[x] = z; usedy[y] = usedz[z] = 1;
            mark(x, y, z, +1);
            int ok = 1;
            for (int u = x+1; u < n && ok; u++) ok = rowok(u);
            if (ok && rec(x+1)) return 1;
            mark(x, y, z, -1);
            usedy[y] = usedz[z] = 0;
        }
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 3) return 2;
    n = atoi(argv[1]); D = atoi(argv[2]); metric = argc > 3 ? atoi(argv[3]) : 0;
    int part = argc > 5 ? atoi(argv[4]) : 0, nparts = argc > 5 ? atoi(argv[5]) : 1;
    if (n > M) return 2;
    for (int i = 3; i < argc; i++) if (argv[i][0] == '-' && argv[i][1] == '-') fk = 1;  /* --facekey */
    R = n - 1;
    int idx = 0, found = 0;
    for (int y0 = 0; y0 < n && !found; y0++) for (int z0 = 0; z0 < n && !found; z0++) {
        if (!fk && 2*y0 >= R) continue;   /* y_0 < y_R and y_0 + y_R <= R imply 2 y_0 < R */
        if (fk && !(y0 <= z0 && 2*z0 <= R)) continue;
        if (idx++ % nparts != part) continue;
        Y[0] = y0; Z[0] = z0; usedy[y0] = usedz[z0] = 1;
        mark(0, y0, z0, +1);
        int ok = 1;
        for (int u = 1; u < n && ok; u++) ok = rowok(u);
        if (ok) found = rec(1);
        if (found) break;
        mark(0, y0, z0, -1);
        usedy[y0] = usedz[z0] = 0;
    }
    printf("RESULT %s n=%d D=%d metric=%d part=%d/%d nodes=%lld\n", found ? "FOUND" : "NONE", n, D, metric, part, nparts, nodes);
    return 0;
}
