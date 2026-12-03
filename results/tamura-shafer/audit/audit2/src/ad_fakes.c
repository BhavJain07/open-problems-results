/* ad_fakes: for each "FAKE ... S=<49 digits> SF=<49 digits>" line: brute-force S_F ~= S over all 7! bijections,
 * associativity of S_F, and own decider on P(S_F) vs P(S). */
#include <stdio.h>
#include "ad_piso.h"
static int perm_iso(uint8_t a[8][8], uint8_t b[8][8], int n) {
    int p[8]; for (int i = 0; i < n; i++) p[i] = i;
    for (;;) { int ok = 1; for (int x = 0; x < n && ok; x++) for (int y = 0; y < n; y++) if (p[a[x][y]] != b[p[x]][p[y]]) { ok = 0; break; } if (ok) return 1;
        int i = n - 2; while (i >= 0 && p[i] > p[i+1]) i--; if (i < 0) return 0; int j = n - 1; while (p[j] < p[i]) j--; int t = p[i]; p[i] = p[j]; p[j] = t;
        for (int a1 = i + 1, b1 = n - 1; a1 < b1; a1++, b1--) { t = p[a1]; p[a1] = p[b1]; p[b1] = t; } }
}
static mag_t PA, PB;
int main(void) {
    char line[512]; int n = 7;
    while (fgets(line, sizeof line, stdin)) {
        char *s = strstr(line, " S="), *f = strstr(line, " SF="); if (!s || !f) continue;
        uint8_t A[8][8], B[8][8]; for (int i = 0; i < 49; i++) { A[i/7][i%7] = s[3+i] - '0'; B[i/7][i%7] = f[4+i] - '0'; }
        int assoc = 1; for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) for (int z = 0; z < n; z++) if (B[B[x][y]][z] != B[x][B[y][z]]) assoc = 0;
        int iso = perm_iso(A, B, n);
        powerset_mag(n, A, PA); powerset_mag(n, B, PB); int r = decide(PA, PB);
        *strstr(line, " S=") = 0;
        printf("%s: S_F semigroup=%d  S_F~=S=%d  P(S_F)~=P(S): %s (reason %d)\n", line, assoc, iso, r == 1 ? "ISOMORPHIC" : r == 0 ? "no" : "undecided", PREASON);
    }
    return 0;
}
