/* dec8.h -- streaming decoder for Smallsemi 0.7.4 order-8 data (data/data8/8diag<d>.gl.gz), following
 * RecoverMultiplicationTableNC in gap/small.gi (size = 8, nr <= 11433106):
 *   file = copyright line + 56 lines, line L (1..56) holds, for every semigroup of that diagonal, the
 *   character for flat (1-based) position 1 + k + 9(i-1) where L = k + 8(i-1), i = 1..7, k = 1..8;
 *   value (0-based) = char - 48.  Diagonal entries (flat 0-based 9i) come from the diagonal d (1-based).
 * Global index: endpositions[diag] + position within file (0-based here).
 * Usage: dec8_run(datadir, indexfile, first_file, last_file, cb) calls cb(global_index, table[64]) in order. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef void (*dec8_cb)(long gidx, const uint8_t *t);
static long dec8_run(const char *datadir, const char *indexfile, int f0, int f1, dec8_cb cb) {
    FILE *ix = fopen(indexfile, "r"); if (!ix) { perror(indexfile); exit(1); }
    char dg[16]; long e0, e1; int fi = 0; long total = 0;
    static char *lines[56]; static size_t cap[56];
    while (fscanf(ix, "%15s %ld %ld", dg, &e0, &e1) == 3) {
        if (fi < f0 || fi > f1) { fi++; continue; }
        char cmd[1024]; snprintf(cmd, sizeof cmd, "gzip -dc '%s/8diag%s.gl.gz'", datadir, dg);
        FILE *p = popen(cmd, "r"); if (!p) { perror("popen"); exit(1); }
        char *buf = NULL; size_t bc = 0; ssize_t len;
        len = getline(&buf, &bc, p); if (len <= 0 || buf[0] != '#') { fprintf(stderr, "bad header %s\n", dg); exit(1); }
        long cnt = -1;
        for (int L = 0; L < 56; L++) {
            len = getline(&lines[L], &cap[L], p); if (len <= 0) { fprintf(stderr, "short file %s\n", dg); exit(1); }
            while (len > 0 && (lines[L][len-1] == '\n' || lines[L][len-1] == '\r')) lines[L][--len] = 0;
            if (cnt < 0) cnt = len; else if (cnt != len) { fprintf(stderr, "ragged %s\n", dg); exit(1); }
        }
        if ((len = getline(&buf, &bc, p)) > 0 && strspn(buf, "\r\n") != (size_t)len) { fprintf(stderr, "extra data %s\n", dg); exit(1); }
        pclose(p); free(buf);
        if (cnt != e1 - e0) { fprintf(stderr, "count mismatch %s: %ld vs %ld\n", dg, cnt, e1 - e0); exit(1); }
        uint8_t t[64];
        for (long s = 0; s < cnt; s++) {
            for (int i = 0; i < 8; i++) t[9*i] = dg[i] - '1';
            for (int L = 1; L <= 56; L++) { int i = (L - 1) / 8 + 1, k = L - 8*(i-1); t[k + 9*(i-1)] = lines[L-1][s] - '0'; }
            cb(e0 + s, t);
        }
        total += cnt; fi++;
    }
    fclose(ix); return total;
}
