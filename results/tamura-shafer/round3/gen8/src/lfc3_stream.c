/* lfc3_stream.c -- runs the round-3 certificate (round3/src/lfc3.c, included unmodified) on a gen8
 * stream, for coverage estimates.  usage: gen8 ... -out split | lfc3_stream [-] [EVERY]
 * Tallies per record (= per class up to iso+anti): no split / Criterion C / LFC enumeration / residual. */
#define main lfc3_original_main
#include "../../src/lfc3.c"
#undef main
#include "gen8fmt.h"
int main(int argc, char **argv) {
    FILE *f = (argc > 1 && strcmp(argv[1], "-")) ? fopen(argv[1], "rb") : stdin;
    long every = argc > 2 ? atol(argv[2]) : 1;
    ts3_header h; if (!f || fread(&h, sizeof h, 1, f) != 1 || memcmp(h.magic, "TS3NIL1", 8)) { fprintf(stderr, "bad input\n"); return 1; }
    n = h.n; long cnt[3] = {0}, tot = 0, idx = 0; uint64_t code;
    long triv0 = 0;
    while (fread(&code, 8, 1, f) == 1) {
        if (idx++ % every) continue;
        uint8_t TT[8][8]; ts3_expand(code, n, h.a, h.s, TT);
        for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) T[x][y] = TT[x][y];
        tot++; triv0 = stat_triv;
        int r = certify(); cnt[r]++;
        if (r == 2) { printf("RESIDUAL code=%llu a=%d s=%d\n", (unsigned long long)code, h.a, h.s); }
        (void)triv0;
    }
    printf("lfc3_stream n=%d a=%d s=%d filter=%s: classes=%ld no-split=%ld criterionC=%ld LFC-enum=%ld residual=%ld "
           "| candidates=%ld invalid=%ld axiom-fail=%ld residual-candidates=%ld\n",
           n, h.a, h.s, h.filter ? "split" : "all", tot, cnt[0], stat_triv, cnt[1] - stat_triv, cnt[2],
           stat_cands, stat_invalid, stat_axfail, stat_resid);
    return 0;
}
