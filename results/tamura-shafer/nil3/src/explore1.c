/* explore1: for every 3-nilpotent S (up to iso) test candidate intrinsic
 * characterisations of atomic colours (singleton products {b}) in Q = P(S):
 *  T1L: the family {N_P(X)} (N_P(X) = {Y : XY = P}) is closed under pairwise intersection (or empty)
 *  T1R: same for {Y : YX = P}
 *  T2 : all |N_P(X)|, |N'_P(X)| are 0 or 2^k - 1
 * Prints counts of (atomic,non-atomic) x (property true/false). */
#include "common.h"
static u128 fam[128]; static int nf;
static int add(u128 v) { for (int i = 0; i < nf; i++) if (fam[i] == v) return i; fam[nf++] = v; return nf-1; }
static int closed(void) {
    for (int i = 0; i < nf; i++) for (int j = i+1; j < nf; j++) {
        u128 v = fam[i] & fam[j]; if (!v) continue; int ok = 0;
        for (int k = 0; k < nf; k++) if (fam[k] == v) { ok = 1; break; }
        if (!ok) return 0; }
    return 1;
}
int main(int argc, char **argv) {
    n = atoi(argv[1]); Q = (1 << n) - 1; char p[256]; long sz, sz2;
    snprintf(p, sizeof p, "%s/au_n%d.tables", argv[2], n); uint8_t *tab = load(p, &sz);
    snprintf(p, sizeof p, "%s/au_n%d.sd", argv[2], n); uint8_t *sd = load(p, &sz2);
    long N = sz / (n*n), cnt[2][8] = {{0}}, nil3 = 0, bad = 0;
    for (long k = 0; k < N; k++) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        set_table(tab + k*n*n, op); if (!is3nil()) continue; nil3++; build_P();
        static int iscol[256]; memset(iscol, 0, sizeof iscol);
        for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) iscol[PR[X][Y]] = 1;
        for (int P = 1; P < 256; P++) if (iscol[P]) {
            int atomic = __builtin_popcount(P) == 1;
            int t1l, t1r, t2 = 1;
            nf = 0; for (int X = 1; X <= Q; X++) { u128 v = 0; for (int Y = 1; Y <= Q; Y++) if (PR[X][Y] == P) v |= (u128)1 << Y; if (v) add(v); int c = pc128(v); if (c & (c+1)) t2 = 0; }
            t1l = closed();
            nf = 0; for (int X = 1; X <= Q; X++) { u128 v = 0; for (int Y = 1; Y <= Q; Y++) if (PR[Y][X] == P) v |= (u128)1 << Y; if (v) add(v); int c = pc128(v); if (c & (c+1)) t2 = 0; }
            t1r = closed();
            cnt[atomic][0]++; cnt[atomic][1] += t1l; cnt[atomic][2] += t1r; cnt[atomic][3] += (t1l && t1r); cnt[atomic][4] += t2;
            if (!atomic && t1l && t1r && bad < 5) { bad++; printf("non-atomic closed: k=%ld op=%d P=%x\n", k, op, P); }
        }
    }
    printf("n=%d 3-nilpotent=%ld\n", n, nil3);
    for (int a = 0; a < 2; a++) printf("%s colours=%ld T1L=%ld T1R=%ld T1both=%ld T2=%ld\n", a ? "atomic    " : "non-atomic", cnt[a][0], cnt[a][1], cnt[a][2], cnt[a][3], cnt[a][4]);
    return 0;
}
