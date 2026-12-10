// Independent stage-2 check: for each permutation set (sigma + listed perms), decide by exhaustive search
// whether extra bits exist making all X_i + X_j invertible, using ONLY Gaussian elimination over GF(2)
// (no combinatorial criterion). X_i and X_i + I are also checked by rank.
// Usage: bitstage_rank w file   (line format as dumped by twostage)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static int W, KM; // KM = number of non-identity members
static int full(const uint32_t *a, const uint32_t *b) {
  uint32_t m[32]; for (int i = 0; i < W; i++) m[i] = a[i] ^ (b ? b[i] : 0);
  for (int col = 0; col < W; col++) { uint32_t bit = 1u << col; int p = -1;
    for (int i = col; i < W; i++) if (m[i] & bit) { p = i; break; }
    if (p < 0) return 0; uint32_t t = m[p]; m[p] = m[col]; m[col] = t;
    for (int i = 0; i < W; i++) if (i != col && (m[i] & bit)) m[i] ^= t; }
  return 1;
}
static int perms[40][32];
static uint32_t opt[40][1024][32]; static int nopt[40];
static uint8_t comp[40][40][1024][128]; // bitsets of compatible options (W*W <= 1024)
static int pick[40];
static int dfs(int i) {
  if (i == KM) return 1;
  for (int o = 0; o < nopt[i]; o++) {
    int ok = 1;
    for (int j = 0; j < i && ok; j++) if (!(comp[j][i][pick[j]][o >> 3] >> (o & 7) & 1)) ok = 0;
    if (!ok) continue;
    pick[i] = o;
    if (dfs(i + 1)) return 1;
  }
  return 0;
}
int main(int argc, char **argv) {
  W = atoi(argv[1]); FILE *f = fopen(argv[2], "r");
  uint32_t I[32]; for (int a = 0; a < W; a++) I[a] = 1u << a;
  static char line[1 << 16]; long long sets = 0, with = 0;
  while (fgets(line, sizeof line, f)) {
    KM = 0;
    for (int a = 0; a < W; a++) perms[0][a] = (a + 1) % W;
    KM = 1; char *s = line;
    while (*s && *s != '\n') {
      for (int a = 0; a < W; a++) { perms[KM][a] = strtol(s, &s, 10); if (*s == ',') s++; }
      KM++; while (*s == ' ') s++;
    }
    for (int i = 0; i < KM; i++) {
      nopt[i] = 0;
      for (int r = 0; r < W; r++) for (int c = 0; c < W; c++) {
        if (perms[i][r] == c) continue;
        uint32_t *m = opt[i][nopt[i]];
        for (int a = 0; a < W; a++) m[a] = 1u << perms[i][a];
        m[r] ^= 1u << c;
        if (full(m, NULL) && full(m, I)) nopt[i]++;
      }
    }
    for (int i = 0; i < KM; i++) for (int j = i + 1; j < KM; j++)
      for (int a = 0; a < nopt[i]; a++) {
        memset(comp[i][j][a], 0, 128);
        for (int b = 0; b < nopt[j]; b++) if (full(opt[i][a], opt[j][b])) comp[i][j][a][b >> 3] |= 1 << (b & 7);
      }
    sets++;
    if (dfs(0)) { with++; if (with <= 3) printf("set %lld admits a code\n", sets); }
    if (sets % 2000 == 0) { fprintf(stderr, "sets=%lld with=%lld\n", sets, with); }
  }
  printf("BITSTAGE_RANK w=%d sets=%lld sets_with_code=%lld\n", W, sets, with);
}
