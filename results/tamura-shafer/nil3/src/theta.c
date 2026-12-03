/* theta: for each 3-nilpotent S, test whether the property
 *   Theta(P): for every X, |N_P(X)|+1 and |N'_P(X)|+1 are powers of 2   (T2)
 *          and every pairwise intersection N_P(X) & N_P(X') (same side) has size 2^k-1 or 0  (T3)
 *          and the families are intersection-closed (T1)
 * holds ONLY for atomic colours.  (Atomic colours always satisfy Theta: N_{b}(X) = P(C_b(X))
 * and N_{b}(X) & N_{b}(X') = N_{b}(X u X').)  Counts S failing ("Theta-ambiguous"). */
#include "common.h"
static u128 fam[128]; static int nf;
static int add(u128 v) { for (int i = 0; i < nf; i++) if (fam[i] == v) return i; fam[nf++] = v; return nf-1; }
static int pow2m1(int c) { return (c & (c+1)) == 0; }
static int test_side(int P, int right, int lvl) {
    nf = 0;
    for (int X = 1; X <= Q; X++) { u128 v = 0; for (int Y = 1; Y <= Q; Y++) if ((right ? PR[Y][X] : PR[X][Y]) == P) v |= (u128)1 << Y; if (!pow2m1(pc128(v))) return 0; if (v) add(v); }
    if (lvl < 2) return 1;
    for (int i = 0; i < nf; i++) for (int j = i+1; j < nf; j++) { u128 v = fam[i] & fam[j]; if (!pow2m1(pc128(v))) return 0;
        if (lvl >= 3 && v) { int ok = 0; for (int k = 0; k < nf; k++) if (fam[k] == v) { ok = 1; break; } if (!ok) return 0; } }
    return 1;
}
int main(int argc, char **argv) {
    n = atoi(argv[1]); Q = (1 << n) - 1; int lvl = atoi(argv[3]); char p[256]; long sz, sz2;
    snprintf(p, sizeof p, "%s/au_n%d.tables", argv[2], n); uint8_t *tab = load(p, &sz);
    snprintf(p, sizeof p, "%s/au_n%d.sd", argv[2], n); uint8_t *sd = load(p, &sz2);
    long N = sz / (n*n), nil3 = 0, amb = 0, atomfail = 0; int shown = 0;
    long k0 = argc > 5 ? atol(argv[4]) : 0, k1 = argc > 5 ? atol(argv[5]) : N;
    for (long k = k0; k < k1 && k < N; k++) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        set_table(tab + k*n*n, op); if (!is3nil()) continue; nil3++; build_P();
        static int iscol[256]; memset(iscol, 0, sizeof iscol);
        for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) iscol[PR[X][Y]] = 1;
        int ambiguous = 0;
        for (int P = 1; P < 256; P++) if (iscol[P]) {
            int atomic = __builtin_popcount(P) == 1;
            int th = test_side(P, 0, lvl) && test_side(P, 1, lvl);
            if (atomic && !th) atomfail++;
            if (!atomic && th) ambiguous = 1;
        }
        if (ambiguous) { amb++; if (shown < 0) shown++; }
    }
    printf("n=%d lvl=%d range=[%ld,%ld) 3-nil=%ld Theta-ambiguous=%ld atomic-failing(should be 0)=%ld\n", n, lvl, k0, k1, nil3, amb, atomfail);
    return 0;
}
