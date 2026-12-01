/* Independent audit tool: read plantri planar_code on stdin, compute the cyclic
   chromatic number (chromatic number of P + all face chords) of each map.
   Prints histogram of chi, max face size, and the rotation of every map with chi >= THRESH.
   Usage: cyc_chi THRESH */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 64
static int n, deg[MAXN], nb[MAXN][MAXN];
static unsigned long long adj[MAXN];
static int col[MAXN], order[MAXN];
static int colour(int i, int k) {
    if (i == n) return 1;
    int v = order[i];
    unsigned used = 0;
    for (int j = 0; j < i; j++) { int u = order[j]; if (adj[v] >> u & 1ULL) used |= 1u << col[u]; }
    for (int c = 0; c < k; c++) if (!(used >> c & 1)) {
        col[v] = c; if (colour(i + 1, k)) return 1;
        if (i == 0) break; /* symmetry: first vertex colour 0 */
    }
    return 0;
}
int main(int argc, char **argv) {
    int thresh = argc > 1 ? atoi(argv[1]) : 7; int ffilter = argc > 2 ? atoi(argv[2]) : 1000; long long skipped = 0;
    char hdr[15];
    if (fread(hdr, 1, 15, stdin) != 15 || strncmp(hdr, ">>planar_code<<", 15)) { fprintf(stderr, "bad header\n"); return 1; }
    long long hist[MAXN] = {0}, count = 0; int maxface_all = 0;
    int c;
    while ((c = getchar()) != EOF) {
        n = c; if (n == 0) { fprintf(stderr, "big n unsupported\n"); return 1; }
        for (int v = 0; v < n; v++) {
            deg[v] = 0;
            while ((c = getchar()) != 0) nb[v][deg[v]++] = c - 1;
        }
        count++;
        for (int v = 0; v < n; v++) adj[v] = 0;
        /* face tracing: dart (u, i) = u -> nb[u][i]; next dart: at w = nb[u][i], position of u in w's list, then next */
        static unsigned char used[MAXN][MAXN];
        for (int v = 0; v < n; v++) memset(used[v], 0, deg[v]);
        int maxface = 0;
        for (int u0 = 0; u0 < n; u0++) for (int i0 = 0; i0 < deg[u0]; i0++) {
            if (used[u0][i0]) continue;
            int fv[MAXN * 2], fl = 0, u = u0, i = i0;
            while (!used[u][i]) {
                used[u][i] = 1; fv[fl++] = u;
                int w = nb[u][i], j;
                for (j = 0; j < deg[w]; j++) if (nb[w][j] == u) break;
                u = w; i = (j + 1) % deg[w];
            }
            if (fl > maxface) maxface = fl;
            for (int a = 0; a < fl; a++) for (int b = 0; b < fl; b++) if (fv[a] != fv[b]) adj[fv[a]] |= 1ULL << fv[b];
        }
        if (maxface > ffilter) { skipped++; continue; }
        if (maxface > maxface_all) maxface_all = maxface;
        /* order: greedy by degree in face-clique graph, then BFS-ish: pick vertex with max neighbours already ordered */
        int in[MAXN] = {0};
        for (int i = 0; i < n; i++) {
            int best = -1, bs = -1, bd = -1;
            for (int v = 0; v < n; v++) if (!in[v]) {
                int s = 0; for (int j = 0; j < i; j++) if (adj[v] >> order[j] & 1ULL) s++;
                int d = __builtin_popcountll(adj[v]);
                if (s > bs || (s == bs && d > bd)) { best = v; bs = s; bd = d; }
            }
            order[i] = best; in[best] = 1;
        }
        int k = 1; while (!colour(0, k)) k++;
        hist[k]++;
        if (k >= thresh) {
            printf("idx=%lld chi=%d n=%d rot:", count - 1, k, n);
            for (int v = 0; v < n; v++) { printf(" "); for (int j = 0; j < deg[v]; j++) printf(j ? ",%d" : "%d", nb[v][j]); }
            printf("\n");
        }
    }
    printf("maps_read=%lld kept=%lld maxface=%d hist:", count, count - skipped, maxface_all);
    for (int k = 0; k < MAXN; k++) if (hist[k]) printf(" chi=%d:%lld", k, hist[k]);
    printf("\n");
    return 0;
}
