/* stats: per (|A|,|N|,|S^2|) census of 3-nilpotent S of order n:
 * total, monochromatic (Thm 6), #with a non-atomic colour passing the F1 tests ("candidate"),
 * #listed in a nonatomic-frame list (optional argv[3]). Optionally dump candidate S (env DUMP). */
#include "common.h"
static u128 NL[256][128], NR[256][128];
static int lg2p1(u128 v) { int c = pc128(v) + 1; if (c & (c-1)) return -1; return __builtin_ctz(c); }
static inline int okc(u128 v) { int c = pc128(v); return c == 0 || (c & 1); }
int main(int argc, char **argv) {
    n = atoi(argv[1]); Q = (1 << n) - 1; char p[256]; long sz, sz2;
    snprintf(p, sizeof p, "%s/au_n%d.tables", argv[2], n); uint8_t *tab = load(p, &sz);
    snprintf(p, sizeof p, "%s/au_n%d.sd", argv[2], n); uint8_t *sd = load(p, &sz2);
    long N = sz / (n*n);
    static char lst[1000000]; if (argc > 3) { FILE *lf = fopen(argv[3], "r"); long kk; int oo; while (fscanf(lf, "%ld %d", &kk, &oo) == 2) lst[kk] |= 1 << oo; fclose(lf); }
    static long tot[9][9][9], mono[9][9][9], cand[9][9][9], nfr[9][9][9];
    int dump = getenv("DUMP") != NULL;
    for (long k = 0; k < N; k++) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        set_table(tab + k*n*n, op); if (!is3nil()) continue;
        int z = zero_of(), Zm = 1 << z, Nm = 0, S2 = 0;
        for (int x = 0; x < n; x++) { int ann = 1; for (int y = 0; y < n; y++) { if (T[x][y] != z || T[y][x] != z) ann = 0; S2 |= 1 << T[x][y]; } if (ann) Nm |= 1 << x; }
        int a = n - __builtin_popcount(Nm), b = __builtin_popcount(Nm), s = __builtin_popcount(S2);
        int rc = 1; for (int x = 0; x < n; x++) { int vr = -1, vc = -1; for (int y = 0; y < n; y++) { int u = T[x][y], w = T[y][x];
            if (u != z) { if (vr >= 0 && vr != u) rc = 0; vr = u; } if (w != z) { if (vc >= 0 && vc != w) rc = 0; vc = w; } } }
        tot[a][b][s]++; mono[a][b][s] += rc; nfr[a][b][s] += (lst[k] >> op) & 1;
        if (rc) continue;
        build_P();
        static int iscol[256]; memset(iscol, 0, sizeof iscol);
        for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) iscol[PR[X][Y]] = 1;
        for (int P = 1; P < 256; P++) if (iscol[P]) for (int X = 1; X <= Q; X++) NL[P][X] = NR[P][X] = 0;
        for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) { NL[PR[X][Y]][X] |= (u128)1 << Y; NR[PR[Y][X]][X] |= (u128)1 << Y; }
        int nc = 0, cands[256];
        for (int P = 1; P < 256; P++) if (iscol[P] && !(P & Zm) && __builtin_popcount(P) > 1) {
            int pass = 1;
            for (int X = 1; X <= Q && pass; X++) if (lg2p1(NL[P][X]) < 0 || lg2p1(NR[P][X]) < 0) pass = 0;
            for (int X = 1; X <= Q && pass; X++) for (int W = 1; W <= Q && pass; W++) {
                u128 aa = NL[P][X], bb = NR[P][X], zl = NL[Zm][W], zr = NR[Zm][W], c = NL[P][W], d = NR[P][W];
                if (!okc(aa & zl) || !okc(aa & zr) || !okc(bb & zl) || !okc(bb & zr) || !okc(aa & c) || !okc(bb & d) || !okc(aa & d) || !okc(bb & c)) pass = 0; }
            if (pass) cands[nc++] = P;
        }
        if (nc) { cand[a][b][s]++;
            if (dump) { printf("S k=%ld op=%d a=%d N=%d s=%d frame=%d z=%d cands:", k, op, a, b, s, (lst[k]>>op)&1, z);
                for (int i = 0; i < nc; i++) printf(" %x", cands[i]); printf("\n");
                for (int x = 0; x < n; x++) if (!(Nm >> x & 1)) { printf("  "); for (int y = 0; y < n; y++) if (!(Nm >> y & 1)) printf("%d", T[x][y]); printf("\n"); } } }
    }
    long G[4] = {0};
    for (int a = 0; a < 9; a++) for (int b = 0; b < 9; b++) for (int s = 0; s < 9; s++) if (tot[a][b][s]) {
        printf("a=%d N=%d s=%d total=%ld mono=%ld cand=%ld nonatomicframe=%ld\n", a, b, s, tot[a][b][s], mono[a][b][s], cand[a][b][s], nfr[a][b][s]);
        G[0] += tot[a][b][s]; G[1] += mono[a][b][s]; G[2] += cand[a][b][s]; G[3] += nfr[a][b][s]; }
    printf("TOTAL n=%d total=%ld mono=%ld cand=%ld nonatomicframe=%ld\n", n, G[0], G[1], G[2], G[3]);
    return 0;
}
