/* gen2ts.c: convert a gen8 TS3NIL1 stream (stdin) to tscert binary records (1 byte n, then n*n bytes) on stdout. */
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include "../gen8/src/gen8fmt.h"
int main(void) {
    ts3_header h; uint64_t code; long cnt = 0;
    if (fread(&h, sizeof h, 1, stdin) != 1 || memcmp(h.magic, "TS3NIL1", 8)) { fprintf(stderr, "bad input\n"); return 1; }
    while (fread(&code, 8, 1, stdin) == 1) {
        uint8_t T[8][8]; ts3_expand(code, h.n, h.a, h.s, T);
        uint8_t rec[1 + 64]; rec[0] = h.n; int k = 1;
        for (int x = 0; x < h.n; x++) for (int y = 0; y < h.n; y++) rec[k++] = T[x][y];
        fwrite(rec, 1, k, stdout); cnt++;
    }
    fprintf(stderr, "gen2ts n=%d a=%d s=%d records=%ld\n", h.n, h.a, h.s, cnt);
    return 0;
}
