/* parity: certificate census.  For each 3-nilpotent S (up to iso) and each colour P of Q = P(S):
 *  level 1: P passes if |N_P(X)| and |N'_P(X)| are odd or 0 for every X       (N_P(X) = {Y: XY = P}, N'_P(X) = {Y: YX = P})
 *  level 2: additionally |N_P(X) & Bz| odd or 0 for every zero-ideal Bz in {N_Z(W), N'_Z(W)} (same for N'_P)
 *  level 3: additionally |N_P(X) & N_P(X')|, |N_P(X) & N'_P(W)| odd or 0 (all side combinations)
 * Every atomic colour passes every level (all sets involved are Boolean ideals P(C)); we CHECK that.
 * Lemma check: every colour P containing 0 with |P| >= 2 fails level 1.
 * S is "certified" if only atomic colours pass.  Certified S are globally determined (Theorem R + this test). */
#include "common.h"
static u128 NL[256][128], NR[256][128];   /* NL[P][X] = {Y : XY = P}, NR[P][X] = {Y : YX = P} */
static inline int okc(u128 v) { int c = pc128(v); return c == 0 || (c & 1); }
static inline int okpow(u128 v) { int c = pc128(v); return (c & (c+1)) == 0; }
int main(int argc, char **argv) {
    n = atoi(argv[1]); Q = (1 << n) - 1; char p[256]; long sz, sz2;
    snprintf(p, sizeof p, "%s/au_n%d.tables", argv[2], n); uint8_t *tab = load(p, &sz);
    snprintf(p, sizeof p, "%s/au_n%d.sd", argv[2], n); uint8_t *sd = load(p, &sz2);
    long N = sz / (n*n), k0 = argc > 4 ? atol(argv[3]) : 0, k1 = argc > 4 ? atol(argv[4]) : N;
    long nil3 = 0, cert[4] = {0}, atomfail = 0, lemmafail = 0, powfail = 0;
    for (long k = k0; k < k1 && k < N; k++) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        set_table(tab + k*n*n, op); if (!is3nil()) continue; nil3++; build_P();
        int z = zero_of(), Zm = 1 << z;
        static int iscol[256]; memset(iscol, 0, sizeof iscol);
        for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) iscol[PR[X][Y]] = 1;
        for (int P = 1; P < 256; P++) if (iscol[P]) for (int X = 1; X <= Q; X++) NL[P][X] = NR[P][X] = 0;
        for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) { NL[PR[X][Y]][X] |= (u128)1 << Y; NR[PR[Y][X]][X] |= (u128)1 << Y; }
        int amb[4] = {0, 0, 0, 0};
        for (int P = 1; P < 256; P++) if (iscol[P]) {
            int atomic = __builtin_popcount(P) == 1, pass = 1, lvl = 0;
            for (int X = 1; X <= Q && pass; X++) if (!okc(NL[P][X]) || !okc(NR[P][X])) pass = 0;
            if (atomic) for (int X = 1; X <= Q; X++) if (!okpow(NL[P][X]) || !okpow(NR[P][X])) powfail++;
            if (!atomic && (P & Zm) && pass) lemmafail++;
            if (pass) { lvl = 1;
                for (int X = 1; X <= Q && pass; X++) for (int W = 1; W <= Q && pass; W++) {
                    u128 a = NL[P][X], b = NR[P][X], zl = NL[Zm][W], zr = NR[Zm][W];
                    if (!okc(a & zl) || !okc(a & zr) || !okc(b & zl) || !okc(b & zr)) pass = 0; }
                if (pass) { lvl = 2;
                    for (int X = 1; X <= Q && pass; X++) for (int W = X; W <= Q && pass; W++) {
                        u128 a = NL[P][X], b = NR[P][X], c = NL[P][W], d = NR[P][W];
                        if (!okc(a & c) || !okc(b & d) || !okc(a & d) || !okc(b & c)) pass = 0; }
                    if (pass) lvl = 3; } }
            if (atomic && lvl != 3) atomfail++;
            if (!atomic) for (int l = 1; l <= 3; l++) if (lvl >= l) amb[l] = 1;
        }
        for (int l = 1; l <= 3; l++) if (!amb[l]) cert[l]++;
    }
    printf("n=%d range=[%ld,%ld) 3-nil=%ld certified: L1=%ld L2=%ld L3=%ld | atomic failing (must be 0)=%ld, atomic non-(2^k-1) (must be 0)=%ld, 0-containing non-atomic passing L1 (must be 0)=%ld\n",
           n, k0, k1, nil3, cert[1], cert[2], cert[3], atomfail, powfail, lemmafail);
    return 0;
}
