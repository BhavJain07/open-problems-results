#define main orig_main
#include "../../scripts/ts_exact.c"
#undef main
#include "harness_common.h"
int main(int argc, char **argv) {
    int nn = atoi(argv[3]), cnt = atoi(argv[4]); hz_s ^= atoll(argv[5]);
    hz_load(argv[1], argv[2], nn); n = nn; M = HZ_M;
    uint8_t *P = malloc(65536), *Q = malloc(65536), *R = malloc(65536), t2[64]; int bad = 0;
    for (int it = 0; it < cnt; it++) {
        int k = hz_rand() % HZ_N, op = HZ_SD[k] ? 0 : hz_rand() & 1; const uint8_t *t = HZ_T + (size_t)k*n*n;
        hz_P(t, op, P); hz_relabelP(P, Q); hz_relabelS(t, t2); hz_P(t2, op, R);
        sparsegraph a, b, c; SG_INIT(a); SG_INIT(b); SG_INIT(c);
        canon(P, M, &a); canon(Q, M, &b); canon(R, M, &c);
        if (!aresame_sg(&a, &b) || !aresame_sg(&a, &c)) { bad++; printf("FAIL k=%d op=%d\n", k, op); }
        SG_FREE(a); SG_FREE(b); SG_FREE(c);
    }
    printf("ts_exact nauty canon n=%d tests=%d failures=%d\n", n, cnt, bad);
    return 0;
}
