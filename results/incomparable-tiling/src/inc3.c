/* inc3.c -- exhaustive search for tilings of a W x H x D integer box by
 * pairwise INCOMPARABLE integer boxes (Croft-Falconer-Guy C5, Grosek).
 *
 * Two boxes are incomparable iff neither fits in the other with faces
 * parallel, i.e. their sorted side triples are incomparable in the
 * componentwise order.  A tiling has >= 2 tiles (the whole box is excluded
 * as a tile type; it is comparable with every other type anyway).
 *
 * Search: corner filling.  The first empty cell c in (z, y, x)-lexicographic
 * order (x fastest) must be the min corner of the tile that covers it, since
 * every cell lexicographically before c is filled.  We try every box
 * (dx,dy,dz) anchored at c that fits in the free space and whose sorted type
 * is incomparable with every type already used (maintained as a bitset of
 * still-allowed types; incomparability is irreflexive, so each type occurs
 * at most once automatically).
 *
 * Symmetry (-s, sound):  among the tiles that contain a corner cell of the
 * container, let t* be the one of least type index (types are distinct, so
 * t* is unique).  Apply the reflection taking a corner of t* to the origin;
 * reflections preserve the container.  If W = H = D, also permute the axes
 * so that t* has dx <= dy <= dz.  Hence every tiling has an image in which
 * (i) the tile at the origin has least type index among all corner tiles,
 * and (ii) for cubes, it has dx <= dy <= dz.  We impose (i) and (ii).
 *
 * Optional sound pruning (-v): the remaining free volume must not exceed the
 * total volume of all still-allowed types (each allowed type can be used at
 * most once).
 *
 * Usage: inc3 W H D [-s] [-v] [-f] [-p maxprint]
 *   -f  stop at the first tiling;  default counts all tilings.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

#define MAXS 16
#define MAXT 1024
#define NW (MAXT / 64)

static int W, H, D, NR;
static uint32_t occ[MAXS * MAXS];
static uint32_t FULL;
static int ntypes, nwords;
static int ta[MAXT], tb[MAXT], tc[MAXT], tvol[MAXT];
static int tidx[MAXS + 1][MAXS + 1][MAXS + 1];
static uint64_t incmask[MAXT][NW]; /* bit u set iff types t,u incomparable */
static uint64_t allowed[MAXS * MAXS * MAXS + 2][NW];
static int opt_sym = 0, opt_vol = 0, opt_first = 0, maxprint = 3;
static long long nodes = 0, nsol = 0;
static int firsttype = -1;
static long long freevol;

static int px[MAXS * MAXS * MAXS], py[MAXS * MAXS * MAXS], pz[MAXS * MAXS * MAXS],
    pdx[MAXS * MAXS * MAXS], pdy[MAXS * MAXS * MAXS], pdz[MAXS * MAXS * MAXS];

static void sort3(int *a, int *b, int *c)
{
    int t;
    if (*a > *b) { t = *a; *a = *b; *b = t; }
    if (*b > *c) { t = *b; *b = *c; *c = t; }
    if (*a > *b) { t = *a; *a = *b; *b = t; }
}

static void print_solution(int depth)
{
    printf("SOLUTION #%lld (%d tiles): ", nsol, depth);
    for (int i = 0; i < depth; i++) {
        int a = pdx[i], b = pdy[i], c = pdz[i];
        sort3(&a, &b, &c);
        printf("[%d,%d,%d;%d,%d,%d](%dx%dx%d) ", px[i], py[i], pz[i], pdx[i], pdy[i], pdz[i], a, b, c);
    }
    printf("\n");
    fflush(stdout);
}

static long long allowed_volume(const uint64_t *al)
{
    long long s = 0;
    for (int w = 0; w < nwords; w++) {
        uint64_t m = al[w];
        while (m) {
            int b = __builtin_ctzll(m);
            m &= m - 1;
            s += tvol[w * 64 + b];
        }
    }
    return s;
}

static int dfs(int r, int depth)
{
    while (r < NR && occ[r] == FULL) r++;
    if (r == NR) {
        nsol++;
        if (nsol <= maxprint) print_solution(depth);
        return opt_first;
    }
    if (opt_vol && allowed_volume(allowed[depth]) < freevol) return 0;
    int z = r / H, y = r % H;
    int x = __builtin_ctz(~occ[r]);
    /* run of free cells from x in this row */
    uint32_t rest = occ[r] >> x; /* occ has no bits >= W, and W <= 16 */
    int maxdx = __builtin_ctz(rest | (1u << (W - x)));
    const uint64_t *al = allowed[depth];
    for (int dx = 1; dx <= maxdx; dx++) {
        uint32_t m = ((1u << dx) - 1) << x;
        int lim = H - y;
        for (int dz = 1; dz <= D - z && lim > 0; dz++) {
            int zz = z + dz - 1, dy = 0;
            const uint32_t *row = &occ[zz * H + y];
            while (dy < lim && !(row[dy] & m)) dy++;
            lim = dy;
            for (dy = 1; dy <= lim; dy++) {
                int t = tidx[dx][dy][dz];
                if (t < 0) continue;
                if (!((al[t >> 6] >> (t & 63)) & 1)) continue;
                if (opt_sym) {
                    if (depth == 0) {
                        if (W == H && H == D && !(dx <= dy && dy <= dz)) continue;
                    } else if (t < firsttype &&
                               (x == 0 || x + dx == W) && (y == 0 || y + dy == H) &&
                               (z == 0 || z + dz == D)) continue;
                }
                nodes++;
                for (int k = 0; k < dz; k++)
                    for (int j = 0; j < dy; j++) occ[(z + k) * H + y + j] |= m;
                for (int w = 0; w < nwords; w++) allowed[depth + 1][w] = al[w] & incmask[t][w];
                px[depth] = x; py[depth] = y; pz[depth] = z;
                pdx[depth] = dx; pdy[depth] = dy; pdz[depth] = dz;
                if (depth == 0) firsttype = t;
                freevol -= dx * dy * dz;
                int stop = dfs(r, depth + 1);
                freevol += dx * dy * dz;
                for (int k = 0; k < dz; k++)
                    for (int j = 0; j < dy; j++) occ[(z + k) * H + y + j] &= ~m;
                if (stop) return 1;
            }
        }
    }
    return 0;
}

int main(int argc, char **argv)
{
    if (argc < 4) {
        fprintf(stderr, "usage: %s W H D [-s] [-v] [-f] [-p maxprint]\n", argv[0]);
        return 2;
    }
    W = atoi(argv[1]); H = atoi(argv[2]); D = atoi(argv[3]);
    if (W < 1 || H < 1 || D < 1 || W > MAXS || H > MAXS || D > MAXS) {
        fprintf(stderr, "sides must be in 1..%d\n", MAXS);
        return 2;
    }
    for (int i = 4; i < argc; i++) {
        if (!strcmp(argv[i], "-s")) opt_sym = 1;
        else if (!strcmp(argv[i], "-v")) opt_vol = 1;
        else if (!strcmp(argv[i], "-f")) opt_first = 1;
        else if (!strcmp(argv[i], "-p") && i + 1 < argc) maxprint = atoi(argv[++i]);
        else { fprintf(stderr, "bad option %s\n", argv[i]); return 2; }
    }
    NR = H * D;
    FULL = (W == 32) ? 0xffffffffu : ((1u << W) - 1);
    int s0 = W, s1 = H, s2 = D;
    sort3(&s0, &s1, &s2);
    /* types: sorted triples that fit in the container, excluding the container */
    memset(tidx, -1, sizeof(tidx));
    ntypes = 0;
    for (int a = 1; a <= s2; a++)
        for (int b = a; b <= s2; b++)
            for (int c = b; c <= s2; c++) {
                if (a > s0 || b > s1 || c > s2) continue;
                if (a == s0 && b == s1 && c == s2) continue;
                if (ntypes >= MAXT) { fprintf(stderr, "too many types\n"); return 3; }
                ta[ntypes] = a; tb[ntypes] = b; tc[ntypes] = c; tvol[ntypes] = a * b * c;
                ntypes++;
            }
    nwords = (ntypes + 63) / 64;
    for (int dx = 1; dx <= W; dx++)
        for (int dy = 1; dy <= H; dy++)
            for (int dz = 1; dz <= D; dz++) {
                int a = dx, b = dy, c = dz;
                sort3(&a, &b, &c);
                int f = -1;
                for (int t = 0; t < ntypes; t++)
                    if (ta[t] == a && tb[t] == b && tc[t] == c) { f = t; break; }
                tidx[dx][dy][dz] = f;
            }
    memset(incmask, 0, sizeof(incmask));
    for (int t = 0; t < ntypes; t++)
        for (int u = 0; u < ntypes; u++) {
            int le = ta[t] <= ta[u] && tb[t] <= tb[u] && tc[t] <= tc[u];
            int ge = ta[t] >= ta[u] && tb[t] >= tb[u] && tc[t] >= tc[u];
            if (!le && !ge) incmask[t][u >> 6] |= 1ull << (u & 63);
        }
    memset(allowed[0], 0, sizeof(allowed[0]));
    for (int t = 0; t < ntypes; t++) allowed[0][t >> 6] |= 1ull << (t & 63);
    memset(occ, 0, sizeof(occ));
    freevol = (long long)W * H * D;
    clock_t c0 = clock();
    dfs(0, 0);
    double sec = (double)(clock() - c0) / CLOCKS_PER_SEC;
    printf("RESULT W=%d H=%d D=%d sym=%d vol=%d first=%d types=%d nodes=%lld tilings=%lld time=%.2fs -> %s\n",
           W, H, D, opt_sym, opt_vol, opt_first, ntypes, nodes, nsol, sec, nsol ? "YES" : "NO");
    return 0;
}
