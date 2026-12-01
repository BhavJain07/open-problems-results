/* m677: specialised finite model search for Eq677  x = y*(x*((y*x)*y))
 * with optional automorphism group (all elements listed) and per-cell domains (bitmasks, n<=64).
 * Exhaustive DFS with propagation; completeness relies only on sound propagation rules:
 *  (R0) rows are permutations (L_y bijective in finite 677 magmas, blueprint Lemma 13.1(i))
 *  (R1) 677 instance (y,x): a=y*x, b=a*y, c=x*b  =>  y*c = x       (and inverse: y*c=x, b known => x*b=c ...)
 *  (R2) derived identity (Lemma 13.1(iii)): u=y*x, v=y*u, w=v*y  =>  u*w = x
 *  (R3) group elements g are automorphisms: g(x)*g(y) = g(x*y)
 * Usage: m677 spec.txt [maxmodels] [timelimit_s]
 * spec: "n G" then G lines of n ints (group elements), then n*n hex masks (row-major domains of x*y).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#define N 64
#define U 255
typedef uint64_t u64;

static int n, G;
static int grp[512][N];
static u64 D0[N][N];
static long long nodes = 0, models = 0, maxmodels = 1;
static double tlimit = 0; static clock_t t0;
static int timed_out = 0;

typedef struct {
    unsigned char T[N][N];
    unsigned char inv[N][N];
    u64 D[N][N];
} St;

/* pending queue of newly set cells */
static int qx[N*N*4], qy[N*N*4], qh, qt;

static int setcell(St *s, int x, int y, int z);

static int assign1(St *s, int x, int y, int z) {
    if (s->T[x][y] != U) return s->T[x][y] == z;
    if (!((s->D[x][y] >> z) & 1)) return 0;
    return setcell(s, x, y, z);
}

static int assign(St *s, int x, int y, int z) {
    if (s->T[x][y] != U) return s->T[x][y] == z;
    if (!((s->D[x][y] >> z) & 1)) return 0;
    for (int g = 0; g < G; g++) {
        if (!assign1(s, grp[g][x], grp[g][y], grp[g][z])) return 0;
    }
    return 1;
}

static int setcell(St *s, int x, int y, int z) {
    if (s->inv[x][z] != U && s->inv[x][z] != y) return 0;
    s->T[x][y] = z; s->D[x][y] = 1ULL << z; s->inv[x][z] = y;
    qx[qt] = x; qy[qt] = y; qt++;
    u64 bit = 1ULL << z;
    for (int yy = 0; yy < n; yy++) {
        if (yy == y) continue;
        if (s->D[x][yy] & bit) {
            s->D[x][yy] &= ~bit;
            if (!s->D[x][yy]) return 0;
        }
    }
    return 1;
}

static int eval1(St *s, int y, int x) {
    int a = s->T[y][x]; if (a == U) return 1;
    int b = s->T[a][y];
    if (b == U) {
        int c = s->inv[y][x];
        if (c != U) { int bb = s->inv[x][c]; if (bb != U) return assign(s, a, y, bb); }
        return 1;
    }
    int c = s->T[x][b];
    if (c != U) return assign(s, y, c, x);
    int c2 = s->inv[y][x];
    if (c2 != U) return assign(s, x, b, c2);
    return 1;
}

static int eval2(St *s, int y, int x) {
    int u = s->T[y][x]; if (u == U) return 1;
    int v = s->T[y][u]; if (v == U) return 1;
    int w = s->T[v][y];
    if (w != U) return assign(s, u, w, x);
    int ww = s->inv[u][x];
    if (ww != U) return assign(s, v, y, ww);
    return 1;
}

static int events(St *s, int p, int q) {
    int v = s->T[p][q];
    int x;
    /* form 1 */
    if (!eval1(s, p, q)) return 0;
    x = s->inv[q][p]; if (x != U && !eval1(s, q, x)) return 0;
    for (int y = 0; y < n; y++) {
        int a = s->T[y][p];
        if (a != U && s->T[a][y] == q) if (!eval1(s, y, p)) return 0;
        if (s->T[y][v] == p) if (!eval1(s, y, p)) return 0;
    }
    if (!eval1(s, p, v)) return 0;
    /* inverse info inv[p][v]=q also affects instances (y, x=?) where x*b = v ... covered by loops */
    for (int y = 0; y < n; y++) {
        /* instances (y,p) with c = inv[y][p] and x*c: c==q? handled: here x=p, inv[x][c]=... */
        if (s->inv[y][p] == v) if (!eval1(s, y, p)) return 0;
    }
    /* form 2 */
    if (!eval2(s, p, q)) return 0;
    x = s->inv[p][q]; if (x != U && !eval2(s, p, x)) return 0;
    { int u = s->inv[q][p]; if (u != U) { x = s->inv[q][u]; if (x != U && !eval2(s, q, x)) return 0; } }
    for (int y = 0; y < n; y++) {
        int xx = s->inv[y][p];
        if (xx != U) { int vv = s->T[y][p]; if (vv != U && s->T[vv][y] == q) if (!eval2(s, y, xx)) return 0; }
        if (s->T[y][v] == p) if (!eval2(s, y, v)) return 0;
    }
    return 1;
}

static int hidden(St *s) {
    /* singletons and hidden singles in rows */
    int changed = 0;
    for (int x = 0; x < n; x++) {
        u64 seen = 0, twice = 0;
        for (int y = 0; y < n; y++) {
            u64 d = s->D[x][y];
            if (s->T[x][y] == U && !(d & (d - 1))) {
                if (!assign(s, x, y, __builtin_ctzll(d))) return -1;
                changed = 1;
                d = s->D[x][y];
            }
            twice |= seen & d; seen |= d;
        }
        u64 all = (n == 64) ? ~0ULL : ((1ULL << n) - 1);
        if ((seen & all) != all) return -1;
        u64 once = seen & ~twice;
        while (once) {
            int z = __builtin_ctzll(once); once &= once - 1;
            if (s->inv[x][z] != U) continue;
            for (int y = 0; y < n; y++) if ((s->D[x][y] >> z) & 1) {
                if (!assign(s, x, y, z)) return -1;
                changed = 1; break;
            }
        }
    }
    return changed;
}

static int propagate(St *s) {
    for (;;) {
        while (qh < qt) {
            int p = qx[qh], q = qy[qh]; qh++;
            if (!events(s, p, q)) return 0;
        }
        int h = hidden(s);
        if (h < 0) return 0;
        if (h == 0 && qh == qt) return 1;
    }
}

static int full_check(St *s) {
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++)
        if (s->T[y][s->T[x][s->T[s->T[y][x]][y]]] != x) return 0;
    return 1;
}

static void report(St *s) {
    int ok = full_check(s);
    int fails = 0;
    for (int x = 0; x < n; x++) if (s->T[s->T[s->T[x][x]][x]][x] != x) fails++;
    printf("MODEL n=%d check677=%d fails255=%d\n", n, ok, fails);
    for (int x = 0; x < n; x++) { for (int y = 0; y < n; y++) printf("%d ", s->T[x][y]); printf("\n"); }
    fflush(stdout);
}

static void dfs(St *s) {
    nodes++;
    if ((nodes & 0xfff) == 0 && tlimit > 0) {
        if ((double)(clock() - t0) / CLOCKS_PER_SEC > tlimit) timed_out = 1;
    }
    if (timed_out || (maxmodels > 0 && models >= maxmodels)) return;
    int bx = -1, by = -1, bc = 99;
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) if (s->T[x][y] == U) {
        int c = __builtin_popcountll(s->D[x][y]);
        if (c < bc) { bc = c; bx = x; by = y; if (c == 2) goto found; }
    }
found:
    if (bx < 0) { models++; report(s); return; }
    u64 d = s->D[bx][by];
    while (d) {
        int z = __builtin_ctzll(d); d &= d - 1;
        St *c = (St *)malloc(sizeof(St));
        memcpy(c, s, sizeof(St));
        qh = qt = 0;
        if (assign(c, bx, by, z) && propagate(c)) dfs(c);
        free(c);
        if (timed_out || (maxmodels > 0 && models >= maxmodels)) return;
    }
}

int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "r");
    if (!f) { perror("spec"); return 1; }
    if (argc > 2) maxmodels = atoll(argv[2]);
    if (argc > 3) tlimit = atof(argv[3]);
    if (fscanf(f, "%d %d", &n, &G) != 2) return 1;
    if (n > N || G > 512) { fprintf(stderr, "too big\n"); return 1; }
    for (int g = 0; g < G; g++) for (int i = 0; i < n; i++) if (fscanf(f, "%d", &grp[g][i]) != 1) return 1;
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) {
        unsigned long long m; if (fscanf(f, "%llx", &m) != 1) return 1; D0[x][y] = m;
    }
    fclose(f);
    t0 = clock();
    St *s = (St *)malloc(sizeof(St));
    memset(s->T, U, sizeof(s->T)); memset(s->inv, U, sizeof(s->inv));
    memcpy(s->D, D0, sizeof(D0));
    /* domains must be group-invariant: intersect over orbit */
    qh = qt = 0;
    int ok = propagate(s);
    if (ok) dfs(s);
    double el = (double)(clock() - t0) / CLOCKS_PER_SEC;
    printf("DONE n=%d G=%d nodes=%lld models=%lld time=%.2f status=%s\n", n, G, nodes, models, el,
           timed_out ? "TIMEOUT" : (models >= maxmodels && maxmodels > 0 ? "STOPPED_AT_MAX" : "EXHAUSTED"));
    return 0;
}
