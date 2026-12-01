/* Independent audit tool: read graph6 lines on stdin; print those that are NOT (k)-colourable. Usage: g6_notcol k */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int n; static unsigned adj[32]; static int col[32], order[32];
static int colour(int i, int k) {
    if (i == n) return 1;
    int v = order[i]; unsigned used = 0;
    for (int j = 0; j < i; j++) if (adj[v] >> order[j] & 1u) used |= 1u << col[order[j]];
    for (int c = 0; c < k; c++) if (!(used >> c & 1)) { col[v] = c; if (colour(i + 1, k)) return 1; if (i == 0) break; }
    return 0;
}
int main(int argc, char **argv) {
    int k = atoi(argv[1]); char line[256]; long long cnt = 0, out = 0;
    while (fgets(line, sizeof line, stdin)) {
        int L = strlen(line); while (L && (line[L-1] == '\n' || line[L-1] == '\r')) line[--L] = 0;
        if (!L) continue;
        cnt++; n = line[0] - 63; memset(adj, 0, sizeof adj);
        int p = 0;
        for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) {
            int byte = 1 + p / 6, bit = 5 - p % 6; p++;
            if ((line[byte] - 63) >> bit & 1) { adj[i] |= 1u << j; adj[j] |= 1u << i; }
        }
        int in[32] = {0};
        for (int i = 0; i < n; i++) { int best = -1, bs = -1, bd = -1;
            for (int v = 0; v < n; v++) if (!in[v]) { int s = 0; for (int j = 0; j < i; j++) if (adj[v] >> order[j] & 1u) s++;
                int d = __builtin_popcount(adj[v]); if (s > bs || (s == bs && d > bd)) { best = v; bs = s; bd = d; } }
            order[i] = best; in[best] = 1; }
        if (!colour(0, k)) { puts(line); out++; }
    }
    fprintf(stderr, "read %lld, not %d-colourable %lld\n", cnt, k, out);
    return 0;
}
