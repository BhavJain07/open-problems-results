/* For each input graph6 T (n <= 32), let G = complement(T).  Prints, for s = 8..12, the
 * maximum number of edges of an induced s-vertex subgraph of G.  Usage: subdens < file */
#include <stdio.h>
#include <string.h>
int main(void) {
    char line[256]; int hist[13][80]; memset(hist, 0, sizeof hist);
    long cnt = 0;
    while (fgets(line, sizeof line, stdin)) {
        int n = line[0] - 63; unsigned adj[32] = {0};
        int k = 0, bitpos = 0; const char *p = line + 1;
        for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) {
            int byte = (p[k / 6] - 63), bit = (byte >> (5 - k % 6)) & 1; k++;
            if (bit) { adj[i] |= 1u << j; adj[j] |= 1u << i; }
        }
        unsigned full = (1u << n) - 1;
        for (int i = 0; i < n; i++) adj[i] = (~adj[i]) & full & ~(1u << i);   /* complement */
        printf("%ld", cnt++);
        for (int s = 8; s <= 12; s++) {
            int best = 0;
            unsigned m = (1u << s) - 1;
            while (m <= full) {
                int e = 0; unsigned x = m;
                while (x) { int v = __builtin_ctz(x); x &= x - 1; e += __builtin_popcount(adj[v] & m); }
                e /= 2; if (e > best) best = e;
                unsigned c = m & -m, r = m + c; m = (((r ^ m) >> 2) / c) | r;   /* Gosper */
            }
            printf(" %d", best); hist[s][best]++;
        }
        printf("\n");
    }
    for (int s = 8; s <= 12; s++) { fprintf(stderr, "s=%d max-induced-edges histogram:", s); for (int e = 0; e < 80; e++) if (hist[s][e]) fprintf(stderr, " %d:%d", e, hist[s][e]); fprintf(stderr, "\n"); }
    return 0;
}
