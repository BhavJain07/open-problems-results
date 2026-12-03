/* validate8: decode all order-8 data, check values in range, associativity, count 3-nilpotent (expect 0),
 * and a few class counts (monoids, bands, commutative, with zero) for cross-checks. */
#include "dec8.h"
static long bad = 0, nil3 = 0, mon = 0, band = 0, comm = 0, nonassoc = 0, n = 0;
static uint64_t chk = 1469598103934665603ULL;
static void cb(long g, const uint8_t *t) {
    n++;
    for (int i = 0; i < 64; i++) { if (t[i] > 7) { bad++; return; } chk = (chk ^ t[i]) * 1099511628211ULL; }
    for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) for (int z = 0; z < 8; z++) if (t[t[x*8+y]*8+z] != t[x*8+t[y*8+z]]) { nonassoc++; return; }
    int c = t[t[0]*8+0], is3 = 1; for (int x = 0; x < 8 && is3; x++) for (int y = 0; y < 8 && is3; y++) for (int z = 0; z < 8; z++) if (t[t[x*8+y]*8+z] != c) { is3 = 0; break; }
    nil3 += is3;
    for (int e = 0; e < 8; e++) { int ok = 1; for (int x = 0; x < 8; x++) if (t[e*8+x] != x || t[x*8+e] != x) ok = 0; if (ok) { mon++; break; } }
    int b = 1; for (int x = 0; x < 8; x++) if (t[x*9] != x) b = 0; band += b;
    int cm = 1; for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) if (t[x*8+y] != t[y*8+x]) cm = 0; comm += cm;
}
int main(int argc, char **argv) {
    long tot = dec8_run(argv[1], argv[2], 0, 100000, cb);
    printf("decoded=%ld out_of_range=%ld nonassociative=%ld 3-nilpotent=%ld monoids=%ld bands=%ld commutative=%ld fnv64=%016llx\n", tot, bad, nonassoc, nil3, mon, band, comm, (unsigned long long)chk);
    return 0;
}
