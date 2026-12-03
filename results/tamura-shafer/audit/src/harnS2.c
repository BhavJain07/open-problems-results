#define main orig_main
#include "../../scripts/ts_stage2.c"
#undef main
#include "harness_common.h"
int main(int argc, char **argv) {
    int nn = atoi(argv[3]), cnt = atoi(argv[4]); hz_s ^= atoll(argv[5]);
    hz_load(argv[1], argv[2], nn); n = nn; M = HZ_M;
    uint8_t *P = malloc(65536), *Q = malloc(65536), *R = malloc(65536), t2[64]; int bad = 0;
    for (int it = 0; it < cnt; it++) {
        int k = hz_rand() % HZ_N, op = HZ_SD[k] ? 0 : hz_rand() & 1; const uint8_t *t = HZ_T + (size_t)k*n*n;
        hz_P(t, op, P); hz_relabelP(P, Q); hz_relabelS(t, t2); hz_P(t2, op, R);
        uint64_t a = inv2(P, M), b = inv2(Q, M), c = inv2(R, M);
        if (a != b || a != c) { bad++; printf("FAIL k=%d op=%d\n", k, op); }
    }
    printf("ts_stage2 inv2 n=%d tests=%d failures=%d\n", n, cnt, bad);
    return 0;
}
