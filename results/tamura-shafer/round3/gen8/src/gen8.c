/* gen8.c -- orderly generator of 3-nilpotent semigroups, one representative per class
 * (up to isomorphism and anti-isomorphism by default, -iso for isomorphism only), stratum by stratum.
 *
 * Stratum (a, s): a = |A| = number of non-annihilators, s = |S^2|; at order n the remaining
 * n - a - s elements are isolated annihilators.  See gen8fmt.h for the representation and README.md
 * for the correctness argument.
 *
 * usage: gen8 -a A -s S [-n N] [-iso] [-out all|split|none] [-o FILE] [-part r/M] [-sample RATE SEED]
 *   -n N        order written into the header (default a+s; must be >= a+s); does not affect the search
 *   -part r/M   only parents (canonical tables on a-1 elements) with index = r mod M are extended
 *   -sample R S only a pseudo-random fraction R of the parents (seed S) is extended (for estimates)
 *   -lev L      parent level for -part/-sample (default a-1)
 * Output on stderr/stdout: counts (anti-classes, self-dual, iso-classes = 2*anti - sd, split ...).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include "gen8fmt.h"
#include "canon_dfs.h"

static int A, S, N, ANTI = 1, OUTMODE = 0 /*0 none 1 all 2 split*/, PART = 0, NPARTS = 1, LEV = -1;
static double RATE = 1.0; static uint64_t SEED = 0;
static cdfs_t D;
static FILE *fout; static uint64_t obuf[4096]; static int onb;
static long n_parent_seen, n_parent_used, n_cand[8], n_canon[8];
static long n_leaf, n_sd, n_split, n_split_sd, n_nonsurj, n_isol, n_out;
static long autdist[8];   /* log2-ish buckets of |Aut| */

static void flush_out(void) { if (onb) { fwrite(obuf, 8, onb, fout); onb = 0; } }

static int has_split(const uint8_t c[8][8], int a) {
    unsigned rz[8], cz[8];
    for (int x = 0; x < a; x++) { rz[x] = cz[x] = 0;
        for (int t = 0; t < a; t++) { if (!c[x][t]) rz[x] |= 1u << t; if (!c[t][x]) cz[x] |= 1u << t; } }
    for (int x = 0; x < a; x++) for (int y = x + 1; y < a; y++) {
        if (rz[x] != rz[y] || cz[x] != cz[y]) continue;               /* different support */
        for (int t = 0; t < a; t++) if (c[x][t] != c[y][t] || c[t][x] != c[t][y]) return 1;  /* not twins */
    }
    return 0;
}

static uint64_t mix(uint64_t z) { z += 0x9e3779b97f4a7c15ULL; z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL; return z ^ (z >> 31); }

static void leaf(int curmax) {
    if (curmax != S - 1) { n_nonsurj++; return; }
    for (int x = 0; x < A; x++) { int nz = 0; for (int t = 0; t < A; t++) if (D.c[x][t] || D.c[t][x]) { nz = 1; break; }
        if (!nz) { n_isol++; return; } }
    n_leaf++;
    int sd = D.nanti > 0; n_sd += sd;
    int b = 0; while ((1L << (b + 1)) <= D.naut && b < 7) b++; autdist[b]++;
    int sp = has_split(D.c, A);
    if (sp) { n_split++; n_split_sd += sd; }
    if (OUTMODE == 1 || (OUTMODE == 2 && sp)) {
        obuf[onb++] = ts3_pack(D.c, A, S); n_out++;
        if (onb == 4096) flush_out();
    }
}

static int cell_x[64], cell_y[64];
static void gen(int j, int curmax);

/* fill the cells of block j (index k = 0..2j) with first-occurrence-valid values, then test */
static void fill(int j, int k, int curmax) {
    if (k == 2 * j + 1) {
        D.e = j + 1; n_cand[j]++;
        if (!cdfs_is_canonical(&D, S, ANTI)) return;
        n_canon[j]++;
        gen(j + 1, curmax);
        return;
    }
    int x = cell_x[j * j + k], y = cell_y[j * j + k];
    int vmax = curmax + 1 < S - 1 ? curmax + 1 : S - 1;
    for (int v = 0; v <= vmax; v++) {
        D.c[x][y] = v;
        fill(j, k + 1, v > curmax ? v : curmax);
    }
    D.c[x][y] = 0;
}

static void gen(int j, int curmax) {
    if (j == LEV) {   /* parent level: partition / sampling */
        long idx = n_parent_seen++;
        if (idx % NPARTS != PART) return;
        if (RATE < 1.0 && (double)(mix(idx ^ (SEED << 32)) >> 11) * (1.0 / 9007199254740992.0) >= RATE) return;
        n_parent_used++;
    }
    if (j == A) { leaf(curmax); return; }
    fill(j, 0, curmax);
}

int main(int argc, char **argv) {
    const char *ofile = NULL;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-a")) A = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-s")) S = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-n")) N = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-iso")) ANTI = 0;
        else if (!strcmp(argv[i], "-lev")) LEV = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-out")) { i++; OUTMODE = !strcmp(argv[i], "all") ? 1 : !strcmp(argv[i], "split") ? 2 : 0; }
        else if (!strcmp(argv[i], "-o")) ofile = argv[++i];
        else if (!strcmp(argv[i], "-part")) { sscanf(argv[++i], "%d/%d", &PART, &NPARTS); }
        else if (!strcmp(argv[i], "-sample")) { RATE = atof(argv[++i]); SEED = strtoull(argv[++i], 0, 10); }
        else { fprintf(stderr, "bad arg %s\n", argv[i]); return 1; }
    }
    if (A < 1 || A > 7 || S < 2 || S > 8 || S - 1 > A * A) { fprintf(stderr, "need 1<=a<=7, 2<=s, s-1<=a^2\n"); return 1; }
    if (!N) N = A + S;
    if (N < A + S || N > 8) { fprintf(stderr, "need a+s <= n <= 8\n"); return 1; }
    if (LEV < 0) LEV = A - 1;
    { int k = 0; for (int j = 0; j < 8; j++) { cell_x[k] = j; cell_y[k] = j; k++;
        for (int i = 0; i < j; i++) { cell_x[k] = i; cell_y[k] = j; k++; cell_x[k] = j; cell_y[k] = i; k++; } } }
    memset(&D, 0, sizeof D);
    if (OUTMODE) {
        fout = ofile ? fopen(ofile, "wb") : stdout;
        if (!fout) { perror(ofile); return 1; }
        ts3_header h; ts3_make_header(&h, N, A, S, ANTI, OUTMODE == 2, PART, NPARTS); fwrite(&h, sizeof h, 1, fout);
    }
    clock_t t0 = clock();
    gen(0, 0);
    double secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
    if (OUTMODE) { flush_out(); if (fout != stdout) fclose(fout); else fflush(stdout); }
    FILE *r = OUTMODE && !ofile ? stderr : stdout;
    fprintf(r, "gen8 a=%d s=%d n=%d mode=%s part=%d/%d lev=%d rate=%g seed=%llu\n", A, S, N, ANTI ? "iso+anti" : "iso",
            PART, NPARTS, LEV, RATE, (unsigned long long)SEED);
    fprintf(r, "  parents seen=%ld used=%ld\n", n_parent_seen, n_parent_used);
    for (int j = 0; j < A; j++) fprintf(r, "  level %d: candidates=%ld canonical=%ld\n", j + 1, n_cand[j], n_canon[j]);
    fprintf(r, "  classes=%ld selfdual=%ld split=%ld split_selfdual=%ld", n_leaf, n_sd, n_split, n_split_sd);
    if (ANTI) fprintf(r, "  => iso-classes=%ld iso-split=%ld", 2 * n_leaf - n_sd, 2 * n_split - n_split_sd);
    fprintf(r, "\n  rejected leaves: nonsurjective=%ld isolated=%ld   written=%ld\n", n_nonsurj, n_isol, n_out);
    fprintf(r, "  |Aut| buckets [1,2-3,4-7,...]:"); for (int b = 0; b < 8; b++) fprintf(r, " %ld", autdist[b]); fprintf(r, "\n");
    fprintf(r, "  cpu=%.2fs\n", secs);
    return 0;
}
