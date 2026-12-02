/* For each input graph6 T (n <= 32), G = complement(T).  For every s-subset S (s = argv[1])
 * with e(G[S]) >= argv[2], print "<input index> <graph6 of G[S]>".  Usage: densesub s emin < file */
#include <stdio.h>
#include <stdlib.h>
static void g6out(long idx, int s, unsigned *sub) {
    char buf[64]; int k = 0, nb = 0, byte = 0; buf[k++] = 63 + s;
    for (int j = 1; j < s; j++) for (int i = 0; i < j; i++) {
        byte = (byte << 1) | ((sub[i] >> j) & 1); nb++;
        if (nb == 6) { buf[k++] = 63 + byte; nb = 0; byte = 0; }
    }
    if (nb) { byte <<= (6 - nb); buf[k++] = 63 + byte; }
    buf[k] = 0; printf("%ld %s\n", idx, buf);
}
int main(int argc, char **argv) {
    int s = atoi(argv[1]), emin = atoi(argv[2]); char line[256]; long cnt = 0;
    while (fgets(line, sizeof line, stdin)) {
        int n = line[0] - 63; unsigned adj[32] = {0}; int k = 0; const char *p = line + 1;
        for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) {
            int bit = ((p[k / 6] - 63) >> (5 - k % 6)) & 1; k++;
            if (bit) { adj[i] |= 1u << j; adj[j] |= 1u << i; }
        }
        unsigned full = (1u << n) - 1;
        for (int i = 0; i < n; i++) adj[i] = (~adj[i]) & full & ~(1u << i);
        unsigned m = (1u << s) - 1;
        while (m <= full) {
            int e = 0; unsigned x = m;
            while (x) { int v = __builtin_ctz(x); x &= x - 1; e += __builtin_popcount(adj[v] & m); }
            if (e / 2 >= emin) {
                int vs[32], c = 0; x = m; while (x) { vs[c++] = __builtin_ctz(x); x &= x - 1; }
                unsigned sub[32];
                for (int a = 0; a < s; a++) { sub[a] = 0; for (int b = 0; b < s; b++) if ((adj[vs[a]] >> vs[b]) & 1) sub[a] |= 1u << b; }
                g6out(cnt, s, sub);
            }
            unsigned c2 = m & -m, r = m + c2; m = (((r ^ m) >> 2) / c2) | r;
        }
        cnt++;
    }
    return 0;
}
