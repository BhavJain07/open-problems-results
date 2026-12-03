/* b8_inv.c -- Program B8, pass 1 (written independently of A8; shares no code with it).
 * Decoder: zlib gzgets, literal transcription of GAP's RecoverMultiplicationTableNC (size 8, nr <= 11433106):
 *   flatmat[1] := 1; for i in [1..7] for k in [1..8]: flatmat[1+k+9(i-1)] := INT_CHAR(data[k+8(i-1)][nr]) - 47;
 *   flatmat[1+9i] := diag[i+1];  table[r][c] = flatmat[(r-1)*8+c] (1-based values).
 * P(S): C[X][y] = {x*y : x in X} by DP over X, then XY = union_{y in Y} C[X][y] by DP over Y.
 * Element profile p(X): [X^2=X], index, period, |XQ|, |QX|, |XQX|, #{Y: Y^2 = X}, #{(Y,Z): YZ = X},
 *   #{Y: XY = YX}, #{Y: XYX = X}, #{Y: XY = Y = YX}.  One refinement round:
 *   q(X) = F(p(X), sum_Y G(p(Y), p(XY), p(YX))), invariant = (sum_X H1(q X), sum_X H2(q X)).
 * Output records: {uint64 a, uint64 b, uint32 nr0 (0-based library index), uint8 transposed, 3 pad}.
 * Usage: b8_inv <datadir> <diag_index> <file_first> <file_last> <out.bin> */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <zlib.h>
static uint64_t rotl(uint64_t x, int r) { return (x << r) | (x >> (64 - r)); }
static uint64_t F(uint64_t a, uint64_t b) { uint64_t h = (a ^ rotl(b, 23)) * 0xff51afd7ed558ccdULL; h ^= h >> 33; h *= 0xc4ceb9fe1a85ec53ULL; h ^= h >> 33; return h; }
static uint64_t G3(uint64_t a, uint64_t b, uint64_t c) { return F(F(a, 0x1234567ULL), F(b ^ 0xabcdefULL, rotl(c, 17))); }
static uint8_t C[256][8], PP[256][256];
static int tab[8][8];
static void build(void) {
    for (int y = 0; y < 8; y++) C[0][y] = 0;
    for (int X = 1; X < 256; X++) { int x = 31 - __builtin_clz(X); int rest = X ^ (1 << x); for (int y = 0; y < 8; y++) C[X][y] = C[rest][y] | (uint8_t)(1 << tab[x][y]); }
    for (int X = 1; X < 256; X++) { PP[X][0] = 0; for (int Y = 1; Y < 256; Y++) { int y = 31 - __builtin_clz(Y); PP[X][Y] = PP[X][Y ^ (1 << y)] | C[X][y]; } }
}
static void profile_inv(uint64_t *oa, uint64_t *ob) {
    uint64_t p[256], q[256]; int fac[256] = {0}, sqr[256] = {0};
    for (int Y = 1; Y < 256; Y++) for (int Z = 1; Z < 256; Z++) fac[PP[Y][Z]]++;
    for (int Y = 1; Y < 256; Y++) sqr[PP[Y][Y]]++;
    for (int X = 1; X < 256; X++) {
        uint64_t rs[4] = {0}, cs[4] = {0}, xs[4] = {0}; int com = 0, reg = 0, twoid = 0;
        for (int Y = 1; Y < 256; Y++) {
            int v = PP[X][Y], w = PP[Y][X], u = PP[v][X];
            rs[v >> 6] |= 1ULL << (v & 63); cs[w >> 6] |= 1ULL << (w & 63); xs[u >> 6] |= 1ULL << (u & 63);
            com += v == w; reg += u == X; twoid += (v == Y && w == Y);
        }
        int nr = 0, nc = 0, nx = 0; for (int i = 0; i < 4; i++) { nr += __builtin_popcountll(rs[i]); nc += __builtin_popcountll(cs[i]); nx += __builtin_popcountll(xs[i]); }
        int pos[256]; for (int i = 0; i < 256; i++) pos[i] = -1; int Z = X, t = 0; while (pos[Z] < 0) { pos[Z] = t++; Z = PP[Z][X]; }
        int index = pos[Z] + 1, period = t - pos[Z];
        uint64_t h = F((uint64_t)(PP[X][X] == X) | (uint64_t)index << 1 | (uint64_t)period << 12, (uint64_t)nr | (uint64_t)nc << 16 | (uint64_t)nx << 32);
        h = F(h, (uint64_t)sqr[X] | (uint64_t)fac[X] << 16 | (uint64_t)com << 40);
        h = F(h, (uint64_t)reg | (uint64_t)twoid << 20);
        p[X] = h;
    }
    for (int X = 1; X < 256; X++) { uint64_t s = 0x9d2c5680ULL; for (int Y = 1; Y < 256; Y++) s += G3(p[Y], p[PP[X][Y]], p[PP[Y][X]]); q[X] = F(p[X], s); }
    uint64_t a = 0, b = 0; for (int X = 1; X < 256; X++) { a += F(q[X], 0x77ULL); b += F(rotl(q[X], 29), 0x3141592653589793ULL); }
    *oa = a; *ob = b;
}
typedef struct { uint64_t a, b; uint32_t nr; uint8_t tr, pad[3]; } recB;
int main(int argc, char **argv) {
    const char *dir = argv[1]; int f0 = atoi(argv[3]), f1 = atoi(argv[4]); FILE *out = fopen(argv[5], "wb");
    FILE *ix = fopen(argv[2], "r"); char dg[16]; long e0, e1; int fi = 0; long nobj = 0, nnull = 0, ndec = 0;
    char **L = malloc(57 * sizeof(char*));
    while (fscanf(ix, "%15s %ld %ld", dg, &e0, &e1) == 3) {
        if (fi < f0 || fi > f1) { fi++; continue; }
        long cnt = e1 - e0; char path[1024]; snprintf(path, sizeof path, "%s/8diag%s.gl.gz", dir, dg);
        gzFile gz = gzopen(path, "rb"); if (!gz) { perror(path); return 1; }
        size_t lcap = cnt + 16; char *hdr = malloc(4096); gzgets(gz, hdr, 4096); if (hdr[0] != '#') { fprintf(stderr, "header\n"); return 1; }
        for (int l = 1; l <= 56; l++) { L[l] = malloc(lcap); if (!gzgets(gz, L[l], (int)lcap)) { fprintf(stderr, "short\n"); return 1; }
            size_t len = strcspn(L[l], "\r\n"); if ((long)len != cnt) { fprintf(stderr, "len mismatch %s line %d: %zu vs %ld\n", dg, l, len, cnt); return 1; } }
        gzclose(gz); free(hdr);
        int diag[9]; for (int i = 1; i <= 8; i++) diag[i] = dg[i-1] - '0';
        for (long nr = 0; nr < cnt; nr++) {
            int flat[65]; flat[1] = 1;
            for (int i = 1; i <= 7; i++) { for (int k = 1; k <= 8; k++) flat[1 + k + 9*(i-1)] = (unsigned char)L[k + 8*(i-1)][nr] - 47; flat[1 + 9*i] = diag[i+1]; }
            int allsame = 1; for (int r = 1; r <= 8; r++) for (int c = 1; c <= 8; c++) { if (flat[(r-1)*8 + c] != flat[1]) allsame = 0; }
            ndec++;
            if (allsame) { nnull++; continue; }
            for (int tr = 0; tr < 2; tr++) {
                for (int r = 1; r <= 8; r++) for (int c = 1; c <= 8; c++) { int v = flat[(r-1)*8 + c] - 1; if (tr) tab[c-1][r-1] = v; else tab[r-1][c-1] = v; }
                build(); recB rec; memset(&rec, 0, sizeof rec); profile_inv(&rec.a, &rec.b); rec.nr = (uint32_t)(e0 + nr); rec.tr = tr;
                fwrite(&rec, sizeof rec, 1, out); nobj++;
            }
        }
        for (int l = 1; l <= 56; l++) free(L[l]);
        fprintf(stderr, "file %d (%s) done, objects %ld\n", fi, dg, nobj); fi++;
    }
    fclose(out); printf("B8 files %d..%d decoded=%ld objects=%ld null=%ld\n", f0, f1, ndec, nobj, nnull); return 0;
}
