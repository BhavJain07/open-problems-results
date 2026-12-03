/* b8groups: read B8 record files (recB: uint64 a,b; uint32 nr; uint8 tr; 3 pad), sort, print groups of equal invariant
 * in A8 group-line format: "<hex> <size> nr:tr ..." */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef struct { uint64_t a, b; uint32_t nr; uint8_t tr, pad[3]; } recB;
static int cmp(const void *p, const void *q) { const recB *x = p, *y = q; if (x->a != y->a) return x->a < y->a ? -1 : 1; if (x->b != y->b) return x->b < y->b ? -1 : 1; if (x->nr != y->nr) return x->nr < y->nr ? -1 : 1; return x->tr - y->tr; }
int main(int argc, char **argv) {
    recB *R = NULL; long n = 0;
    for (int i = 1; i < argc; i++) { FILE *f = fopen(argv[i], "rb"); fseek(f, 0, SEEK_END); long k = ftell(f) / sizeof(recB); rewind(f); R = realloc(R, (n + k) * sizeof(recB)); if (fread(R + n, sizeof(recB), k, f) != (size_t)k) return 1; fclose(f); n += k; }
    qsort(R, n, sizeof(recB), cmp); long groups = 0, distinct = 0;
    for (long i = 0; i < n; ) { long j = i; while (j < n && R[j].a == R[i].a && R[j].b == R[i].b) j++; distinct++;
        if (j - i > 1) { groups++; printf("%016llx%016llx %ld", (unsigned long long)R[i].a, (unsigned long long)R[i].b, j - i); for (long k = i; k < j; k++) printf(" %u:%u", R[k].nr, R[k].tr); printf("\n"); }
        i = j; }
    fprintf(stderr, "B8 subset: objects=%ld distinct=%ld groups=%ld\n", n, distinct, groups);
    return 0;
}
