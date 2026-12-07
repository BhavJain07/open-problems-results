// Separation oracle for the D4-symmetrised dual of the 5x5 stationary LP, binary word of length 5.
// Pattern P: 25 bits, cell (r,c) -> bit 5r+c, bit=1 means 'A'.
// c(P) = # of the 8 oriented lines through the centre (middle row, middle column, 2 diagonals)
//        reading WORD.
// f: function on 5x4 blocks (5 rows, 4 cols), bit 4r+c.
// val(P) = c(P) + f(cols0-3) - f(cols1-4) + f(T(rows0-3)) - f(T(rows1-4)),
// where T(rows a..a+3) is the 5x4 block B[r][c] = P[a+c][r].
// usage: sep2 WORD Ffile t eps K outfile
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static uint32_t Tb[4][5][32];  // which (0 hl,1 hr,2 vt,3 vb), row r, 5-bit row chunk -> block bits
static int lines[8][5];

int main(int argc, char **argv) {
  const char *w = argv[1];
  double *F = malloc(sizeof(double) << 20);
  FILE *f = fopen(argv[2], "rb");
  if (fread(F, sizeof(double), 1 << 20, f) != (1 << 20)) { fprintf(stderr, "short\n"); return 1; }
  fclose(f);
  double t = atof(argv[3]), eps = atof(argv[4]); long K = atol(argv[5]);
  int dirs[8][2] = {{0,1},{0,-1},{1,0},{-1,0},{1,1},{-1,-1},{1,-1},{-1,1}};
  for (int k = 0; k < 8; k++) for (int i = 0; i < 5; i++) {
    int r = 2 + (i - 2) * dirs[k][0], c = 2 + (i - 2) * dirs[k][1];
    lines[k][i] = 5 * r + c;
  }
  uint32_t wantA[8], mask[8];
  for (int k = 0; k < 8; k++) { wantA[k] = 0; mask[k] = 0; for (int i = 0; i < 5; i++) { mask[k] |= 1u << lines[k][i]; if (w[i] == 'A') wantA[k] |= 1u << lines[k][i]; } }
  for (int r = 0; r < 5; r++) for (int m = 0; m < 32; m++) {
    uint32_t a = 0, b = 0, cc = 0, d = 0;
    for (int c = 0; c < 5; c++) {
      if (!((m >> c) & 1)) continue;
      if (c <= 3) a |= 1u << (4 * r + c);
      if (c >= 1) b |= 1u << (4 * r + c - 1);
      // vt: rows 0..3 : block[rr=c][cc=r]
      if (r <= 3) cc |= 1u << (4 * c + r);
      if (r >= 1) d |= 1u << (4 * c + r - 1);
    }
    Tb[0][r][m] = a; Tb[1][r][m] = b; Tb[2][r][m] = cc; Tb[3][r][m] = d;
  }
  uint32_t *buf = malloc(sizeof(uint32_t) * (K * 4 + 16)); float *bv = malloc(sizeof(float) * (K * 4 + 16));
  long nb = 0; double thr = t + eps; long nviol = 0; double mx = -1e300; uint32_t argmx = 0;
  for (uint32_t P = 0; P < (1u << 25); P++) {
    int cv = 0;
    for (int k = 0; k < 8; k++) cv += ((P & mask[k]) == wantA[k]);
    uint32_t q[4] = {0, 0, 0, 0};
    for (int r = 0; r < 5; r++) { uint32_t m = (P >> (5 * r)) & 31; q[0] |= Tb[0][r][m]; q[1] |= Tb[1][r][m]; q[2] |= Tb[2][r][m]; q[3] |= Tb[3][r][m]; }
    double v = cv + F[q[0]] - F[q[1]] + F[q[2]] - F[q[3]];
    if (v > mx) { mx = v; argmx = P; }
    if (v > t + eps) {
      nviol++;
      if (v > thr) {
        buf[nb] = P; bv[nb] = (float)v; nb++;
        if (nb >= K * 4) {
          float *tmp = malloc(sizeof(float) * nb); memcpy(tmp, bv, sizeof(float) * nb);
          long lo_ = 0, hi_ = nb - 1, k = nb - K;
          while (lo_ < hi_) {
            float piv = tmp[(lo_ + hi_) / 2]; long i = lo_, j = hi_;
            while (i <= j) { while (tmp[i] < piv) i++; while (tmp[j] > piv) j--; if (i <= j) { float x = tmp[i]; tmp[i] = tmp[j]; tmp[j] = x; i++; j--; } }
            if (k <= j) hi_ = j; else if (k >= i) lo_ = i; else break;
          }
          thr = tmp[k]; free(tmp);
          long m = 0; for (long z = 0; z < nb; z++) if (bv[z] >= thr) { buf[m] = buf[z]; bv[m] = bv[z]; m++; }
          nb = m;
        }
      }
    }
  }
  FILE *o = fopen(argv[6], "wb"); fwrite(buf, sizeof(uint32_t), nb, o); fclose(o);
  printf("max %.12f argmax %u nviol %ld written %ld\n", mx, argmx, nviol, nb);
  return 0;
}
