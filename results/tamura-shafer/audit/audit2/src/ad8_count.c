/* ad8_count: load packed canonical forms, sort, count distinct; FNV64 of decoded tables (validate8 formula). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static int c24(const void *a, const void *b) { return memcmp(a, b, 24); }
int main(int argc, char **argv) {
    /* argv: cfA cfB tabA tabB */
    long n = 0; uint8_t *buf = NULL;
    for (int i = 1; i <= 2; i++) { FILE *f = fopen(argv[i], "rb"); fseek(f, 0, SEEK_END); long k = ftell(f) / 24; rewind(f); buf = realloc(buf, (n + k) * 24); if (fread(buf + 24*n, 24, k, f) != (size_t)k) return 1; fclose(f); n += k; }
    qsort(buf, n, 24, c24); long d = 0; for (long i = 0; i < n; i++) if (!i || memcmp(buf + 24*(i-1), buf + 24*i, 24)) d++;
    printf("canonical forms: objects=%ld distinct=%ld\n", n, d); free(buf);
    uint64_t chk = 1469598103934665603ULL; long nt = 0;
    for (int i = 3; i <= 4; i++) { FILE *f = fopen(argv[i], "rb"); uint8_t pk[24];
        while (fread(pk, 24, 1, f) == 1) { nt++; for (int a = 0; a < 64; a++) { int bit = 3*a; uint32_t v = pk[bit >> 3] >> (bit & 7); if ((bit & 7) > 5) v |= (uint32_t)pk[(bit >> 3) + 1] << (8 - (bit & 7)); v &= 7; chk = (chk ^ v) * 1099511628211ULL; } }
        fclose(f); }
    printf("tables=%ld fnv64=%016llx\n", nt, (unsigned long long)chk);
    return 0;
}
