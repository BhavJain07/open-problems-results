/* ad8_scan.c -- AUDIT2: decode data8 files [f0,f1], check every table, canonical forms of S and S^op.
 * Outputs (prefix P):
 *   P.tab : 24-byte packed table per entry (gidx order within the range)
 *   P.cf  : 24-byte packed canonical form of every object class (S; plus S^op if S not self-dual)
 *   P.sd  : 0-based gidx of self-dual entries (text)
 *   P.mon : 0-based gidx of monoid entries (text)
 * Usage: ad8_scan <datadir> <idx8.txt> <f0> <f1> <prefix> */
#include "ad8_common.h"
int main(int argc, char **argv) {
    read_idx(argv[2]); int f0 = atoi(argv[3]), f1 = atoi(argv[4]); char p[2048];
    snprintf(p, sizeof p, "%s.tab", argv[5]); FILE *ftab = fopen(p, "wb");
    snprintf(p, sizeof p, "%s.cf", argv[5]); FILE *fcf = fopen(p, "wb");
    snprintf(p, sizeof p, "%s.sd", argv[5]); FILE *fsd = fopen(p, "w");
    snprintf(p, sizeof p, "%s.mon", argv[5]); FILE *fmon = fopen(p, "w");
    long n = 0, bad = 0, nonassoc = 0, nil3 = 0, mon = 0, sd = 0, sdmon = 0, objs = 0, comm = 0, band = 0, maxperm = 0, totperm = 0, nullsg = 0;
    for (int fi = f0; fi <= f1 && fi < NIDX; fi++) {
        load_file(argv[1], fi);
        for (long nr = 1; nr <= DCNT; nr++) {
            long g = IDX[fi].start + nr - 1; uint8_t t[8][8], u[8][8]; decode(fi, nr, t); n++;
            int ok = 1; for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) if (t[x][y] > 7) ok = 0;
            if (!ok) { bad++; continue; }
            for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) for (int z = 0; z < 8; z++) if (t[t[x][y]][z] != t[x][t[y][z]]) ok = 0;
            if (!ok) { nonassoc++; continue; }
            { cf_t raw; memcpy(raw.v, t, 64); uint8_t pk[24]; pack24(&raw, pk); fwrite(pk, 24, 1, ftab); }
            int z0 = t[t[0][0]][0], is3 = 1; for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) for (int w = 0; w < 8; w++) if (t[t[x][y]][w] != z0) is3 = 0;
            int isnull = 1; for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) if (t[x][y] != t[0][0]) isnull = 0;
            nil3 += is3; nullsg += isnull;
            int ismon = 0; for (int e = 0; e < 8 && !ismon; e++) { int ok2 = 1; for (int x = 0; x < 8; x++) if (t[e][x] != x || t[x][e] != x) ok2 = 0; ismon = ok2; }
            int cm = 1; for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) if (t[x][y] != t[y][x]) cm = 0;
            int bd = 1; for (int x = 0; x < 8; x++) if (t[x][x] != x) bd = 0;
            mon += ismon; comm += cm; band += bd; if (ismon) fprintf(fmon, "%ld\n", g);
            if (isnull) continue;   /* the null semigroup is 3-nilpotent: not an object of the order-8 claim */
            CPERMS = 0; cf_t a = canon8(t); long pa = CPERMS; transpose8(t, u); CPERMS = 0; cf_t b = canon8(u); long pb = CPERMS;
            totperm += pa + pb; if (pa > maxperm) maxperm = pa; if (pb > maxperm) maxperm = pb;
            uint8_t pk[24]; pack24(&a, pk); fwrite(pk, 24, 1, fcf); objs++;
            if (memcmp(a.v, b.v, 64) == 0) { sd++; sdmon += ismon; fprintf(fsd, "%ld\n", g); }
            else { pack24(&b, pk); fwrite(pk, 24, 1, fcf); objs++; }
        }
        fprintf(stderr, "file %d done n=%ld\n", fi, n);
    }
    fclose(ftab); fclose(fcf); fclose(fsd); fclose(fmon);
    printf("files %d..%d decoded=%ld out_of_range=%ld nonassoc=%ld 3nil=%ld null=%ld monoids=%ld commutative=%ld bands=%ld self-dual(non-null)=%ld self-dual-monoids=%ld class_objects=%ld perms_total=%ld perms_max=%ld\n",
           f0, f1, n, bad, nonassoc, nil3, nullsg, mon, comm, band, sd, sdmon, objs, totperm, maxperm);
    return 0;
}
