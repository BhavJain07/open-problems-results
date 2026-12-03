/* wlsep: 1-WL colour refinement on the magma Q = P(S) for every 3-nilpotent S.
 * Checks whether the stable colouring separates (a) atomic colours {b} from other
 * elements of Q^2 and (b) the set Sigma u Ann (bi-functional X) from the rest.
 * Reports the number of refinement rounds needed for separation. Exact (no hashing):
 * colours are ranks of sorted signatures. */
#include "common.h"
static int col[128], ncol;
static int cmpint(const void *a, const void *b) { int x = *(const int*)a, y = *(const int*)b; return (x > y) - (x < y); }
/* signature of X: (col[X], sorted list of (col[Y]*K + col[XY])*K2 + col[YX]) */
static int sig[128][130];
static int *pre[128], npre[128];      /* sorted preimage lists: col[Y]*128+col[Y'] for YY' = X */
static int cmpsig(const void *a, const void *b) { int i1 = *(const int*)a, i2 = *(const int*)b; const int *x = sig[i1], *y = sig[i2]; for (int i = 0; i <= Q; i++) if (x[i] != y[i]) return (x[i] > y[i]) - (x[i] < y[i]);
    if (npre[i1] != npre[i2]) return (npre[i1] > npre[i2]) - (npre[i1] < npre[i2]);
    for (int i = 0; i < npre[i1]; i++) if (pre[i1][i] != pre[i2][i]) return (pre[i1][i] > pre[i2][i]) - (pre[i1][i] < pre[i2][i]); return 0; }
static int refine(void) {
    int K = 128;
    for (int X = 1; X <= Q; X++) { sig[X][0] = col[X]; int t[128]; for (int Y = 1; Y <= Q; Y++) t[Y-1] = (col[Y]*K + col[PR[X][Y]])*K + col[PR[Y][X]]; qsort(t, Q, sizeof(int), cmpint); memcpy(&sig[X][1], t, Q*sizeof(int)); npre[X] = 0; }
    for (int Y = 1; Y <= Q; Y++) for (int Y2 = 1; Y2 <= Q; Y2++) { int X = PR[Y][Y2]; pre[X][npre[X]++] = col[Y]*K + col[Y2]; }
    for (int X = 1; X <= Q; X++) qsort(pre[X], npre[X], sizeof(int), cmpint);
    int ord[128]; for (int i = 0; i < Q; i++) ord[i] = i+1; qsort(ord, Q, sizeof(int), cmpsig);
    int nc = 0, newc[128]; for (int i = 0; i < Q; i++) { if (i && cmpsig(&ord[i-1], &ord[i])) nc++; newc[ord[i]] = nc; }
    nc++; int changed = nc != ncol; for (int X = 1; X <= Q; X++) col[X] = newc[X]; ncol = nc; return changed;
}
int main(int argc, char **argv) {
    n = atoi(argv[1]); Q = (1 << n) - 1; char p[256]; long sz, sz2;
    snprintf(p, sizeof p, "%s/au_n%d.tables", argv[2], n); uint8_t *tab = load(p, &sz);
    snprintf(p, sizeof p, "%s/au_n%d.sd", argv[2], n); uint8_t *sd = load(p, &sz2);
    for (int i = 0; i < 128; i++) pre[i] = malloc(sizeof(int)*128*128);
    long N = sz / (n*n), nil3 = 0, failA = 0, failS = 0, rhist[16] = {0};
    for (long k = 0; k < N; k++) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        set_table(tab + k*n*n, op); if (!is3nil()) continue; nil3++; build_P();
        int z = zero_of(); int Nmask = 0; for (int x = 0; x < n; x++) { int ann = 1; for (int y = 0; y < n; y++) if (T[x][y] != z || T[y][x] != z) ann = 0; if (ann) Nmask |= 1 << x; }
        /* targets */
        int isprod[256] = {0}; for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) isprod[PR[X][Y]] = 1;
        int atom[128], bif[128];
        for (int X = 1; X <= Q; X++) {
            atom[X] = isprod[X] && __builtin_popcount(X) == 1;
            int ok = 1; for (int a = 0; a < n; a++) if (X >> a & 1) for (int b = 0; b < n; b++) if (X >> b & 1) for (int y = 0; y < n; y++) if (T[a][y] != T[b][y] || T[y][a] != T[y][b]) ok = 0;
            bif[X] = ok; /* subset of a twin class (incl. subsets of N) */
        }
        for (int X = 1; X <= Q; X++) col[X] = 0; ncol = 1; int r = 0, sepA = -1, sepS = -1;
        for (;;) {
            /* separated? every colour class pure w.r.t. target */
            int okA = 1, okS = 1; int seenA[128], seenS[128]; for (int c = 0; c < 128; c++) seenA[c] = seenS[c] = -1;
            for (int X = 1; X <= Q; X++) { int c = col[X]; if (seenA[c] < 0) seenA[c] = atom[X]; else if (seenA[c] != atom[X]) okA = 0; if (seenS[c] < 0) seenS[c] = bif[X]; else if (seenS[c] != bif[X]) okS = 0; }
            if (okA && sepA < 0) sepA = r; if (okS && sepS < 0) sepS = r;
            if (!refine()) break; r++;
        }
        if (sepA < 0) { failA++; if (failA <= 12 && op == 0) { printf("FAIL k=%ld op=%d zero=%d\n", k, op, z); for (int x = 0; x < n; x++) { for (int y = 0; y < n; y++) printf("%d", T[x][y]); printf("\n"); }
              for (int X = 1; X <= Q; X++) if (isprod[X] && 0) { printf("  colour %02x atom=%d WLclass=%d members:", X, atom[X], col[X]); for (int Y = 1; Y <= Q; Y++) if (col[Y] == col[X]) printf(" %02x", Y); printf("\n"); } } }
        else rhist[sepA]++;
        if (sepS < 0) failS++;
    }
    printf("n=%d 3-nil=%ld  WL fails to separate atomic colours: %ld; fails to separate bifunctional: %ld; rounds-to-separate-atomic hist:", n, nil3, failA, failS);
    for (int i = 0; i < 16; i++) if (rhist[i]) printf(" %d:%ld", i, rhist[i]); printf("\n");
    return 0;
}
