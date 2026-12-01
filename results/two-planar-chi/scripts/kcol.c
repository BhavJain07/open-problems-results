/* kcol: fast exact k-colourability filter (DSATUR backtracking, n <= 64).
 *
 *   kcol g6 K   < graphs.g6     : prints graph6 lines that are NOT K-colourable
 *   kcol pc K   < maps.pc       : plantri planar_code; for each plane map builds the
 *                                 face-clique graph (u~v iff u,v share a face) and
 *                                 prints a histogram of chi (exact, min(chi, K+1))
 *                                 and the index of every map whose face-clique graph is
 *                                 not K-colourable.
 * Summary goes to stderr.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef uint64_t set;
static int n;
static set adj[64];
static int col[64];
static long long nodes;

static int popc(set x) { return __builtin_popcountll(x); }

static int rec(int ncol, int K, int done) {
    if (done == n) return 1;
    nodes++;
    /* choose uncoloured vertex with max saturation, tie: max degree to uncoloured */
    int best = -1, bs = -1, bd = -1;
    set used[64];
    for (int v = 0; v < n; v++) {
        if (col[v] >= 0) continue;
        set cs = 0;
        set nb = adj[v];
        while (nb) { int u = __builtin_ctzll(nb); nb &= nb - 1; if (col[u] >= 0) cs |= (set)1 << col[u]; }
        used[v] = cs;
        int s = popc(cs);
        if (s >= K) return 0;
        int d = 0; nb = adj[v];
        while (nb) { int u = __builtin_ctzll(nb); nb &= nb - 1; if (col[u] < 0) d++; }
        if (s > bs || (s == bs && d > bd)) { best = v; bs = s; bd = d; }
    }
    int v = best;
    for (int c = 0; c < K && c <= ncol; c++) {
        if (used[v] >> c & 1) continue;
        col[v] = c;
        if (rec(c == ncol ? ncol + 1 : ncol, K, done + 1)) return 1;
        col[v] = -1;
    }
    return 0;
}

static int colourable(int K) {
    for (int i = 0; i < n; i++) col[i] = -1;
    return rec(0, K, 0);
}

static int chi_upto(int K) { /* returns chi if <= K, else K+1 */
    for (int k = 1; k <= K; k++) if (colourable(k)) return k;
    return K + 1;
}

static int read_g6(char *s) {
    int p = 0;
    n = s[p++] - 63;
    for (int i = 0; i < n; i++) adj[i] = 0;
    int bit = 0; int val = 0, have = 0;
    for (int j = 1; j < n; j++)
        for (int i = 0; i < j; i++) {
            if (have == 0) { val = s[p++] - 63; have = 6; }
            have--;
            if (val >> have & 1) { adj[i] |= (set)1 << j; adj[j] |= (set)1 << i; }
            bit++;
        }
    return n;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage\n"); return 1; }
    int K = atoi(argv[2]);
    if (!strcmp(argv[1], "g6")) {
        char line[4096]; long long cnt = 0, bad = 0;
        while (fgets(line, sizeof line, stdin)) {
            if (line[0] == '>') continue;
            line[strcspn(line, "\n")] = 0;
            read_g6(line); cnt++;
            if (!colourable(K)) { bad++; puts(line); fflush(stdout); }
        }
        fprintf(stderr, "kcol g6 K=%d: %lld graphs, %lld not %d-colourable, nodes=%lld\n", K, cnt, bad, K, nodes);
        return 0;
    }
    if (!strcmp(argv[1], "pc")) {
        char hdr[15];
        if (fread(hdr, 1, 15, stdin) != 15 || memcmp(hdr, ">>planar_code<<", 15)) { fprintf(stderr, "bad header\n"); return 1; }
        static int rot[64][64], deg[64];
        long long hist[70] = {0}; long long idx = 0;
        int T = argc > 3 ? atoi(argv[3]) : K + 1;  /* print maps with chi >= T */
        int c;
        while ((c = getchar()) != EOF) {
            n = c;
            if (n >= 64 || n == 0) { fprintf(stderr, "n too large\n"); return 1; }
            for (int v = 0; v < n; v++) {
                deg[v] = 0;
                while ((c = getchar()) != 0) rot[v][deg[v]++] = c - 1;
            }
            for (int v = 0; v < n; v++) adj[v] = 0;
            /* trace faces: next(a->b) = (b -> succ_b(a)) */
            static unsigned char seen[64][64];
            for (int v = 0; v < n; v++) for (int i = 0; i < deg[v]; i++) seen[v][i] = 0;
            int maxf = 0;
            for (int v = 0; v < n; v++) for (int i = 0; i < deg[v]; i++) {
                if (seen[v][i]) continue;
                int fv[256], fl = 0;
                int a = v, ia = i;
                while (!seen[a][ia]) {
                    seen[a][ia] = 1; fv[fl++] = a;
                    int b = rot[a][ia];
                    int j; for (j = 0; j < deg[b]; j++) if (rot[b][j] == a) break;
                    int jn = (j + 1) % deg[b];
                    a = b; ia = jn;
                }
                if (fl > maxf) maxf = fl;
                for (int x = 0; x < fl; x++) for (int y = 0; y < fl; y++)
                    if (fv[x] != fv[y]) adj[fv[x]] |= (set)1 << fv[y];
            }
            int ch = chi_upto(K);
            hist[ch]++;
            if (ch >= T) {
                printf("idx=%lld chi=%d%s n=%d rot:", idx, ch, ch > K ? "+" : "", n);
                for (int v = 0; v < n; v++) { printf(" "); for (int i = 0; i < deg[v]; i++) printf("%s%d", i ? "," : "", rot[v][i]); }
                printf("\n"); fflush(stdout);
            }
            idx++;
        }
        fprintf(stderr, "kcol pc K=%d: %lld maps;", K, idx);
        for (int k = 0; k <= K + 1; k++) if (hist[k]) fprintf(stderr, " chi=%d%s:%lld", k, k > K ? "+" : "", hist[k]);
        fprintf(stderr, " nodes=%lld\n", nodes);
        return 0;
    }
    return 1;
}
