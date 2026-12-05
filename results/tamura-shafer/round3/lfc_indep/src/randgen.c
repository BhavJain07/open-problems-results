/* randgen: uniform labelled random 3-nilpotent tables of order n in stratum
 * (a = |A|, |N| = n - a, s = |S^2|), written in the tscert binary stream format.
 * Element 0 = z, 1..s-1 = non-zero products, s..|N|-1 isolated annihilators,
 * |N|..n-1 = A.  A x A entries uniform in {0..s-1}; tables in which some value
 * is not hit or some element of A is an annihilator are rejected.
 * Optional filter "split": only emit tables with a split support class.
 * usage: randgen n a s count seed [split] > out.bin
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static uint64_t st;
static uint64_t rnd(void) { st ^= st << 13; st ^= st >> 7; st ^= st << 17; return st; }

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: randgen n a s count seed [split]\n"); return 1; }
    int n = atoi(argv[1]), a = atoi(argv[2]), s = atoi(argv[3]);
    long count = atol(argv[4]);
    st = 0x9E3779B97F4A7C15ull ^ (uint64_t)atoll(argv[5]) * 0x2545F4914F6CDD1Dull;
    int splitonly = argc > 6 && !strcmp(argv[6], "split");
    int nN = n - a;
    if (s > nN || a < 1) { fprintf(stderr, "bad stratum\n"); return 1; }
    unsigned char t[8][8];
    long out = 0, tries = 0;
    while (out < count) {
        tries++;
        memset(t, 0, sizeof t);
        int hit = 1; /* z is always in S^2 (products with annihilators) */
        for (int x = nN; x < n; x++) for (int y = nN; y < n; y++) { t[x][y] = (unsigned char)(rnd() % s); hit |= 1 << t[x][y]; }
        if (hit != (1 << s) - 1) continue;
        int ok = 1;
        for (int x = nN; x < n && ok; x++) {
            int nz = 0;
            for (int y = nN; y < n; y++) if (t[x][y] || t[y][x]) nz = 1;
            if (!nz) ok = 0;
        }
        if (!ok) continue;
        if (splitonly) {
            int sp = 0;
            for (int x = nN; x < n && !sp; x++) for (int y = x + 1; y < n && !sp; y++) {
                int same = 1, twin = 1;
                for (int w = 0; w < n; w++) {
                    if ((t[x][w] == 0) != (t[y][w] == 0) || (t[w][x] == 0) != (t[w][y] == 0)) same = 0;
                    if (t[x][w] != t[y][w] || t[w][x] != t[w][y]) twin = 0;
                }
                if (same && !twin) sp = 1;
            }
            if (!sp) continue;
        }
        unsigned char nb = (unsigned char)n;
        fwrite(&nb, 1, 1, stdout);
        for (int x = 0; x < n; x++) fwrite(t[x], 1, n, stdout);
        out++;
    }
    fprintf(stderr, "randgen n=%d a=%d s=%d: %ld tables from %ld tries\n", n, a, s, out, tries);
    return 0;
}
