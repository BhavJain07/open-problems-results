/* explore2: print non-atomic colours P passing T2 (all |N_P(X)|,|N'_P(X)| in {0,2^k-1}) */
#include "common.h"
int main(int argc, char **argv) {
    n = atoi(argv[1]); Q = (1 << n) - 1; char p[256]; long sz, sz2; int lim = atoi(argv[3]);
    snprintf(p, sizeof p, "%s/au_n%d.tables", argv[2], n); uint8_t *tab = load(p, &sz);
    snprintf(p, sizeof p, "%s/au_n%d.sd", argv[2], n); uint8_t *sd = load(p, &sz2);
    long N = sz / (n*n); int shown = 0;
    for (long k = 0; k < N && shown < lim; k++) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        set_table(tab + k*n*n, op); if (!is3nil()) continue; build_P();
        static int iscol[256]; memset(iscol, 0, sizeof iscol);
        for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) iscol[PR[X][Y]] = 1;
        for (int P = 1; P < 256; P++) if (iscol[P] && __builtin_popcount(P) > 1) {
            int t2 = 1;
            for (int X = 1; X <= Q; X++) { int c = 0, d = 0; for (int Y = 1; Y <= Q; Y++) { c += PR[X][Y] == P; d += PR[Y][X] == P; } if ((c & (c+1)) || (d & (d+1))) t2 = 0; }
            if (t2) { shown++; printf("k=%ld op=%d zero=%d P=%x table:\n", k, op, zero_of(), P);
                for (int x = 0; x < n; x++) { for (int y = 0; y < n; y++) printf("%d", T[x][y]); printf("\n"); }
                int sizes[256] = {0}; for (int X = 1; X <= Q; X++) { int c = 0; for (int Y = 1; Y <= Q; Y++) c += PR[X][Y] == P; sizes[c]++; }
                printf("  |N_P(X)| histogram:"); for (int c = 0; c < 256; c++) if (sizes[c]) printf(" %d:%d", c, sizes[c]); printf("\n"); }
        }
    }
    return 0;
}
