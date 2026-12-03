#define main orig_main
#include "../../scripts/ts_check.c"
#undef main
#include "harness_common.h"
int main(int argc, char **argv) {
    int nn = atoi(argv[3]), cnt = atoi(argv[4]); hz_s ^= atoll(argv[5]);
    hz_load(argv[1], argv[2], nn); n = nn; M = HZ_M;
    uint8_t *P = malloc(65536), *Q = malloc(65536), *R = malloc(65536), t2[64]; int bad = 0, badiso = 0; long mx = 0; int phi[256];
    for (int it = 0; it < cnt; it++) {
        int k = hz_rand() % HZ_N, op = HZ_SD[k] ? 0 : hz_rand() & 1; const uint8_t *t = HZ_T + (size_t)k*n*n;
        hz_P(t, op, P); hz_relabelP(P, Q); hz_relabelS(t, t2); hz_P(t2, op, R);
        h128 a = J(P, M), b = J(Q, M), c = J(R, M);
        if (a.a != b.a || a.b != b.b || a.a != c.a || a.b != c.b) { bad++; printf("J FAIL k=%d op=%d\n", k, op); }
        long nd; int r1 = iso_test(P, Q, M, phi, &nd); if (nd > mx) mx = nd;
        int r2 = iso_test(P, R, M, phi, &nd); if (nd > mx) mx = nd;
        if (!r1 || !r2) { badiso++; printf("ISO FAIL k=%d op=%d r1=%d r2=%d\n", k, op, r1, r2); }
    }
    printf("ts_check J+iso_test n=%d tests=%d J_failures=%d iso_failures=%d max_nodes=%ld\n", n, cnt, bad, badiso, mx);
    return 0;
}
