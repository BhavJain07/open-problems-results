/* lib2stream: convert a decoded Smallsemi library (raw n*n byte tables, one per
 * entry, plus a 1-byte-per-entry self-duality flag file) into the tscert input
 * stream, keeping only 3-nilpotent tables and adding S^op for every entry that
 * is not flagged self-dual.
 *
 * Stream format (binary): records, each = 1 byte n, then n*n bytes t[x][y]
 * (row-major, entries in 0..n-1).
 * Map file (text): one line "rec k op" per record (k = 0-based library index).
 *
 * usage: lib2stream n tables sdflags out.bin out.map
 */
#include <stdio.h>
#include <stdlib.h>

static int is3nil(int n, const unsigned char *t) {
    int z = t[t[0] * n + 0];
    for (int x = 0; x < n; x++)
        for (int y = 0; y < n; y++) {
            int xy = t[x * n + y];
            for (int w = 0; w < n; w++) {
                if (t[xy * n + w] != z) return 0;
                if (t[x * n + t[y * n + w]] != z) return 0;
            }
        }
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 6) { fprintf(stderr, "usage: lib2stream n tables sd out.bin out.map\n"); return 1; }
    int n = atoi(argv[1]);
    FILE *ft = fopen(argv[2], "rb"), *fs = fopen(argv[3], "rb");
    FILE *fo = fopen(argv[4], "wb"), *fm = fopen(argv[5], "w");
    if (!ft || !fs || !fo || !fm) { perror("open"); return 1; }
    unsigned char t[64], u[64];
    long k = 0, rec = 0, nil = 0;
    int sd;
    while (fread(t, 1, n * n, ft) == (size_t)(n * n)) {
        if ((sd = fgetc(fs)) == EOF) { fprintf(stderr, "sd file short\n"); return 1; }
        for (int i = 0; i < n * n; i++) if (t[i] >= n) { fprintf(stderr, "bad entry k=%ld\n", k); return 1; }
        if (is3nil(n, t)) {
            nil++;
            unsigned char nb = (unsigned char)n;
            fwrite(&nb, 1, 1, fo); fwrite(t, 1, n * n, fo);
            fprintf(fm, "%ld %ld 0\n", rec++, k);
            if (!sd) {
                for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) u[x * n + y] = t[y * n + x];
                fwrite(&nb, 1, 1, fo); fwrite(u, 1, n * n, fo);
                fprintf(fm, "%ld %ld 1\n", rec++, k);
            }
        }
        k++;
    }
    if (fgetc(fs) != EOF) { fprintf(stderr, "sd file long\n"); return 1; }
    fprintf(stderr, "n=%d library entries %ld, 3-nil entries %ld, records (with opposites) %ld\n", n, k, nil, rec);
    fclose(fo); fclose(fm);
    return 0;
}
