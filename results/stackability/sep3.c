// Separation oracle / exact checker core for the 3D ABB stationary LP on 3x3x3 windows.
// Pattern P: 27 bits, cell (x,y,z) -> bit 9x+3y+z, bit=1 means 'A'.
// c(P) = [center is B] * #{antipodal pairs (u,-u) around centre with different letters}.
// Slab for axis i (lo: x_i in {0,1}, hi: x_i in {1,2}), local coords (s,a,b), bit 9s+3a+b,
// (a,b) = the two other coordinates in increasing axis order.
// val(P) = c(P) + sum_i F[lo_i(P)] - F[hi_i(P)].
//
// usage: sep3 Ffile(double[2^18]) t eps K outfile   -> writes up to K most violated patterns (uint32)
//        and prints max val and number of violations.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static uint32_t T[3][2][3][512];  // axis, lo/hi, x-layer chunk -> slab bits

static void build_tables(void) {
  memset(T, 0, sizeof T);
  for (int ax = 0; ax < 3; ax++)
    for (int hl = 0; hl < 2; hl++)
      for (int layer = 0; layer < 3; layer++)
        for (int m = 0; m < 512; m++) {
          uint32_t out = 0;
          for (int y = 0; y < 3; y++)
            for (int z = 0; z < 3; z++) {
              if (!((m >> (3 * y + z)) & 1)) continue;
              int c[3] = {layer, y, z};
              int s = c[ax] - hl;
              if (s < 0 || s > 1) continue;
              int o[2], k = 0;
              for (int j = 0; j < 3; j++) if (j != ax) o[k++] = c[j];
              out |= 1u << (9 * s + 3 * o[0] + o[1]);
            }
          T[ax][hl][layer][m] = out;
        }
}

static inline int cval(uint32_t P) {
  if ((P >> 13) & 1) return 0;
  int s = 0;
  for (int j = 0; j < 13; j++) s += ((P >> j) ^ (P >> (26 - j))) & 1;
  return s;
}

int main(int argc, char **argv) {
  build_tables();
  double *F = malloc(sizeof(double) << 18);
  FILE *f = fopen(argv[1], "rb");
  if (fread(F, sizeof(double), 1 << 18, f) != (1 << 18)) { fprintf(stderr, "short F\n"); return 1; }
  fclose(f);
  double t = atof(argv[2]), eps = atof(argv[3]);
  long K = atol(argv[4]);
  // keep K most violated via simple threshold buffer
  uint32_t *buf = malloc(sizeof(uint32_t) * (K * 4 + 16));
  float *bv = malloc(sizeof(float) * (K * 4 + 16));
  long nb = 0; double thr = t + eps; long nviol = 0; double mx = -1e300; uint32_t argmx = 0;
  for (uint32_t P = 0; P < (1u << 27); P++) {
    uint32_t c0 = P & 511, c1 = (P >> 9) & 511, c2 = P >> 18;
    double v = cval(P);
    for (int ax = 0; ax < 3; ax++) {
      uint32_t lo = T[ax][0][0][c0] | T[ax][0][1][c1] | T[ax][0][2][c2];
      uint32_t hi = T[ax][1][0][c0] | T[ax][1][1][c1] | T[ax][1][2][c2];
      v += F[lo] - F[hi];
    }
    if (v > mx) { mx = v; argmx = P; }
    if (v > t + eps) {
      nviol++;
      if (v > thr) {
        buf[nb] = P; bv[nb] = (float)v; nb++;
        if (nb >= K * 4) {  // raise threshold to median-ish: keep top K
          // nth element by simple selection: find value threshold via sort copy
          float *tmp = malloc(sizeof(float) * nb); memcpy(tmp, bv, sizeof(float) * nb);
          // partial: quickselect
          long lo_ = 0, hi_ = nb - 1, k = nb - K;
          while (lo_ < hi_) {
            float piv = tmp[(lo_ + hi_) / 2]; long i = lo_, j = hi_;
            while (i <= j) { while (tmp[i] < piv) i++; while (tmp[j] > piv) j--; if (i <= j) { float x = tmp[i]; tmp[i] = tmp[j]; tmp[j] = x; i++; j--; } }
            if (k <= j) hi_ = j; else if (k >= i) lo_ = i; else break;
          }
          thr = tmp[k]; free(tmp);
          long m = 0; for (long q = 0; q < nb; q++) if (bv[q] >= thr) { buf[m] = buf[q]; bv[m] = bv[q]; m++; }
          nb = m;
        }
      }
    }
  }
  FILE *o = fopen(argv[5], "wb"); fwrite(buf, sizeof(uint32_t), nb, o); fclose(o);
  printf("max %.12f argmax %u nviol %ld written %ld\n", mx, argmx, nviol, nb);
  return 0;
}
