// Exact checker (integer arithmetic) for 3D ABB potential certificates on 3x3x3 windows.
// usage: check3 Fint.bin D
//   Fint.bin: int64[2^18], potential f(slab) * D, slab bit convention 9s+3a+b (s = thickness
//   coordinate, (a,b) = the other two coordinates in increasing axis order).
// Prints M = max over all 2^27 windows P of  D*c(P) + sum_axes (f(lo)-f(hi)) * ... (as integer),
// so the certified bound is C_3(ABB) <= M / D.
// Window cells indexed directly by coordinates here (no lookup tables shared with sep3.c).
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

int main(int argc, char **argv) {
  int64_t *F = malloc(sizeof(int64_t) << 18);
  FILE *f = fopen(argv[1], "rb");
  if (fread(F, 8, 1 << 18, f) != (1 << 18)) { fprintf(stderr, "short\n"); return 1; }
  fclose(f);
  int64_t D = atoll(argv[2]);
  // precompute, for each axis and lo/hi, the list of (window cell -> slab bit)
  int src[3][2][18], dst[3][2][18];
  for (int ax = 0; ax < 3; ax++) for (int hl = 0; hl < 2; hl++) {
    int k = 0;
    for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) for (int z = 0; z < 3; z++) {
      int c[3] = {x, y, z};
      int s = c[ax] - hl; if (s < 0 || s > 1) continue;
      int o0 = ax == 0 ? y : x, o1 = ax == 2 ? y : z;
      src[ax][hl][k] = 9 * x + 3 * y + z; dst[ax][hl][k] = 9 * s + 3 * o0 + o1; k++;
    }
  }
  int64_t best = INT64_MIN; uint32_t arg = 0; long tight = 0;
  // iterate over the 18 non-x=1-layer... simple full loop; split P = (layer0, layer1, layer2)
  static uint32_t part[3][2][3][512];
  for (int ax = 0; ax < 3; ax++) for (int hl = 0; hl < 2; hl++) for (int L = 0; L < 3; L++) for (int m = 0; m < 512; m++) {
    uint32_t v = 0;
    for (int k = 0; k < 18; k++) { int cell = src[ax][hl][k]; if (cell / 9 == L && ((m >> (cell % 9)) & 1)) v |= 1u << dst[ax][hl][k]; }
    part[ax][hl][L][m] = v;
  }
  for (uint32_t P = 0; P < (1u << 27); P++) {
    // c(P): centre (1,1,1) must be B; count antipodal neighbour pairs with exactly one A
    int64_t c = 0;
    if (!((P >> 13) & 1)) {
      for (int dx = -1; dx <= 1; dx++) for (int dy = -1; dy <= 1; dy++) for (int dz = -1; dz <= 1; dz++) {
        if (!dx && !dy && !dz) continue;
        int a = (P >> (9 * (1 - dx) + 3 * (1 - dy) + (1 - dz))) & 1;  // start cell (A) = centre - v
        int b = (P >> (9 * (1 + dx) + 3 * (1 + dy) + (1 + dz))) & 1;  // end cell (B) = centre + v
        c += (a == 1 && b == 0);
      }
    }
    int64_t v = D * c;
    uint32_t m0 = P & 511, m1 = (P >> 9) & 511, m2 = P >> 18;
    for (int ax = 0; ax < 3; ax++) {
      uint32_t lo = part[ax][0][0][m0] | part[ax][0][1][m1] | part[ax][0][2][m2];
      uint32_t hi = part[ax][1][0][m0] | part[ax][1][1][m1] | part[ax][1][2][m2];
      v += F[lo] - F[hi];
    }
    if (v > best) { best = v; arg = P; tight = 0; }
    if (v == best) tight++;
  }
  printf("max numerator %lld over D %lld (= %.9f), attained by %ld windows, e.g. %u\n", (long long)best, (long long)D, (double)best / D, tight, arg);
  return 0;
}
