/* common.h -- shared helpers for the 3-nilpotent exploration/verification tools.
 * Tables: audit/work/au_n{n}.tables (N records of n*n bytes, t[x*n+y] = xy),
 * au_n{n}.sd (1 byte per record, 1 = self-dual).  Opposites of non-self-dual
 * records are visited as well (op flag), giving all semigroups up to isomorphism. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef unsigned __int128 u128;
static int n, Q;                 /* |S| = n, |P(S)| = Q = 2^n - 1, elements 1..Q */
static uint8_t T[8][8];          /* S table (after op) */
static uint8_t PR[128][128];     /* P(S) table: PR[X][Y] = XY (bitmask) */
static uint8_t *load(const char *path, long *sz) {
    FILE *f = fopen(path, "rb"); if (!f) { perror(path); exit(1); }
    fseek(f, 0, SEEK_END); *sz = ftell(f); rewind(f);
    uint8_t *b = malloc(*sz); if (fread(b, 1, *sz, f) != (size_t)*sz) exit(1); fclose(f); return b;
}
static void set_table(const uint8_t *t, int op) {
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) T[x][y] = op ? t[y*n+x] : t[x*n+y];
}
static int is3nil(void) {
    int c = T[T[0][0]][0];
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) for (int z = 0; z < n; z++)
        if (T[T[x][y]][z] != c) return 0;
    return 1;
}
static int zero_of(void) { return T[T[0][0]][0]; }
static void build_P(void) {
    static uint8_t lx[8][128];
    for (int x = 0; x < n; x++) { lx[x][0] = 0; for (int m = 1; m <= Q; m++) { int y = __builtin_ctz(m); lx[x][m] = lx[x][m & (m-1)] | (1u << T[x][y]); } }
    for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) { int r = 0; for (int x = 0; x < n; x++) if (X >> x & 1) r |= lx[x][Y]; PR[X][Y] = r; }
}
static inline int pc128(u128 v) { return __builtin_popcountll((uint64_t)v) + __builtin_popcountll((uint64_t)(v >> 64)); }
