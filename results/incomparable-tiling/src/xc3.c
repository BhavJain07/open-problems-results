/* xc3.c -- independent second program: counts tilings of a W x H x D box by
 * pairwise incomparable integer boxes, as an exact cover problem solved with
 * Knuth's dancing links (Algorithm X with secondary items).
 *
 * Written independently of inc3.c:
 *   - options are all placements (x,y,z,dx,dy,dz) inside the box, except the
 *     whole box;
 *   - primary items: the W*H*D unit cells (each covered exactly once);
 *   - secondary items: one for every unordered pair {P,Q} of box shapes
 *     (shape = multiset of side lengths) such that P fits in Q or Q fits in
 *     P, including P = Q.  "Fits" is tested from the definition: some
 *     permutation of P's sides is <= Q's sides coordinatewise.  A placement
 *     of shape S covers every pair item containing S, so two chosen
 *     placements can never have comparable (or equal) shapes;
 *   - branching on the primary item with fewest remaining options (MRV);
 *   - no symmetry breaking, so it counts every tiling.
 *
 * Usage: xc3 W H D
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef struct { int L, R, U, D, top; } Node;

static Node *nd;
static int *len;
static int nitems, nprimary, nnodes, cap;
static long long count = 0, updates = 0;
static int W, H, D;

static int newnode(void)
{
    if (nnodes >= cap) {
        cap = cap ? 2 * cap : 1 << 20;
        nd = realloc(nd, sizeof(Node) * cap);
        if (!nd) { fprintf(stderr, "oom\n"); exit(3); }
    }
    return nnodes++;
}

/* header nodes 0..nitems; 0 is the root, whose list holds primary items only */
static void init_items(int np, int ns)
{
    nprimary = np; nitems = np + ns;
    nnodes = 0;
    for (int i = 0; i <= nitems; i++) {
        int k = newnode();
        nd[k].U = nd[k].D = k; nd[k].top = k;
    }
    len = calloc(nitems + 1, sizeof(int));
    for (int i = 0; i <= nprimary; i++) {
        nd[i].L = (i == 0) ? nprimary : i - 1;
        nd[i].R = (i == nprimary) ? 0 : i + 1;
    }
    for (int i = nprimary + 1; i <= nitems; i++) nd[i].L = nd[i].R = i;
}

static void add_option(const int *items, int k)
{
    int first = -1, prev = -1;
    for (int j = 0; j < k; j++) {
        int it = items[j];
        int x = newnode();
        nd[x].top = it;
        nd[x].D = it; nd[x].U = nd[it].U;
        nd[nd[it].U].D = x; nd[it].U = x;
        len[it]++;
        if (first < 0) { first = x; nd[x].L = nd[x].R = x; }
        else { nd[x].L = prev; nd[x].R = first; nd[prev].R = x; nd[first].L = x; }
        prev = x;
    }
}

static void cover(int c)
{
    nd[nd[c].R].L = nd[c].L; nd[nd[c].L].R = nd[c].R;
    for (int i = nd[c].D; i != c; i = nd[i].D)
        for (int j = nd[i].R; j != i; j = nd[j].R) {
            nd[nd[j].D].U = nd[j].U; nd[nd[j].U].D = nd[j].D;
            len[nd[j].top]--; updates++;
        }
}

static void uncover(int c)
{
    for (int i = nd[c].U; i != c; i = nd[i].U)
        for (int j = nd[i].L; j != i; j = nd[j].L) {
            len[nd[j].top]++;
            nd[nd[j].D].U = j; nd[nd[j].U].D = j;
        }
    nd[nd[c].R].L = c; nd[nd[c].L].R = c;
}

static void search(void)
{
    if (nd[0].R == 0) { count++; return; }
    int best = -1, bl = 1 << 30;
    for (int c = nd[0].R; c != 0; c = nd[c].R)
        if (len[c] < bl) { bl = len[c]; best = c; if (bl == 0) break; }
    if (bl == 0) return;
    cover(best);
    for (int r = nd[best].D; r != best; r = nd[r].D) {
        for (int j = nd[r].R; j != r; j = nd[j].R) cover(nd[j].top);
        search();
        for (int j = nd[r].L; j != r; j = nd[j].L) uncover(nd[j].top);
    }
    uncover(best);
}

/* shape p fits in shape q (some permutation of p <= q coordinatewise) */
static int fits(const int *p, const int *q)
{
    static const int perm[6][3] = {{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
    for (int s = 0; s < 6; s++)
        if (p[perm[s][0]] <= q[0] && p[perm[s][1]] <= q[1] && p[perm[s][2]] <= q[2]) return 1;
    return 0;
}

static void desc3(int *a, int *b, int *c)
{
    int t;
    if (*a < *b) { t = *a; *a = *b; *b = t; }
    if (*b < *c) { t = *b; *b = *c; *c = t; }
    if (*a < *b) { t = *a; *a = *b; *b = t; }
}

static int shapeid[13][13][13];
static int sh[2000][3], nsh = 0;
static int pairid[2000][2000];

int main(int argc, char **argv)
{
    if (argc != 4) { fprintf(stderr, "usage: %s W H D\n", argv[0]); return 2; }
    W = atoi(argv[1]); H = atoi(argv[2]); D = atoi(argv[3]);
    if (W < 1 || H < 1 || D < 1 || W > 12 || H > 12 || D > 12) { fprintf(stderr, "sides 1..12\n"); return 2; }
    /* shapes, keyed by descending side triple, that occur as some placement */
    memset(shapeid, -1, sizeof(shapeid));
    for (int dx = 1; dx <= W; dx++)
        for (int dy = 1; dy <= H; dy++)
            for (int dz = 1; dz <= D; dz++) {
                if (dx == W && dy == H && dz == D) continue;
                int a = dx, b = dy, c = dz;
                desc3(&a, &b, &c);
                if (shapeid[a][b][c] < 0) {
                    sh[nsh][0] = a; sh[nsh][1] = b; sh[nsh][2] = c;
                    shapeid[a][b][c] = nsh++;
                }
            }
    int npairs = 0;
    for (int i = 0; i < nsh; i++)
        for (int j = i; j < nsh; j++) {
            if (i == j || fits(sh[i], sh[j]) || fits(sh[j], sh[i]))
                pairid[i][j] = pairid[j][i] = npairs++;
            else
                pairid[i][j] = pairid[j][i] = -1;
        }
    int ncells = W * H * D;
    init_items(ncells, npairs);
    int *buf = malloc(sizeof(int) * (ncells + npairs + 4));
    long long nopt = 0;
    for (int dx = 1; dx <= W; dx++)
        for (int dy = 1; dy <= H; dy++)
            for (int dz = 1; dz <= D; dz++) {
                if (dx == W && dy == H && dz == D) continue;
                int a = dx, b = dy, c = dz;
                desc3(&a, &b, &c);
                int s = shapeid[a][b][c];
                for (int x = 0; x + dx <= W; x++)
                    for (int y = 0; y + dy <= H; y++)
                        for (int z = 0; z + dz <= D; z++) {
                            int k = 0;
                            for (int i = x; i < x + dx; i++)
                                for (int j = y; j < y + dy; j++)
                                    for (int l = z; l < z + dz; l++)
                                        buf[k++] = 1 + i + W * (j + H * l);
                            for (int u = 0; u < nsh; u++)
                                if (pairid[s][u] >= 0) buf[k++] = 1 + ncells + pairid[s][u];
                            add_option(buf, k);
                            nopt++;
                        }
            }
    clock_t c0 = clock();
    search();
    double sec = (double)(clock() - c0) / CLOCKS_PER_SEC;
    printf("XC W=%d H=%d D=%d shapes=%d pairitems=%d options=%lld updates=%lld tilings=%lld time=%.2fs -> %s\n",
           W, H, D, nsh, npairs, nopt, updates, count, sec, count ? "YES" : "NO");
    return 0;
}
