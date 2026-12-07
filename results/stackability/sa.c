// Simulated annealing search for dense periodic grids (d = 2 or 3).
// usage: sa WORD d n1 n2 [n3] iters restarts seed
// Prints best count/size found and the grid when it beats the target ratio given by env TARGET (num/den) if set.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static int d, n[3], N, L, K;
static int w[16];
static int ndir;
static int dirs[26][3];
static unsigned char *g, *best;

static unsigned long long rs = 88172645463325252ULL;
static inline unsigned long long rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

static inline int idx(int x, int y, int z) {
  x %= n[0]; if (x < 0) x += n[0];
  y %= n[1]; if (y < 0) y += n[1];
  z %= n[2]; if (z < 0) z += n[2];
  return (x * n[1] + y) * n[2] + z;
}
static inline void coords(int p, int *c) { c[2] = p % n[2]; p /= n[2]; c[1] = p % n[1]; c[0] = p / n[1]; }

static int app(int p, int k) {  // appearance at p in dir k?
  int c[3]; coords(p, c);
  for (int i = 0; i < L; i++) {
    int q = idx(c[0] + i * dirs[k][0], c[1] + i * dirs[k][1], c[2] + i * dirs[k][2]);
    if (g[q] != w[i]) return 0;
  }
  return 1;
}
static int local(int p) {  // # appearances whose line contains p (counted with multiplicity-safe dedupe)
  int c[3]; coords(p, c); int s = 0;
  for (int k = 0; k < ndir; k++)
    for (int i = 0; i < L; i++) {
      int q = idx(c[0] - i * dirs[k][0], c[1] - i * dirs[k][1], c[2] - i * dirs[k][2]);
      // avoid double counting when line wraps onto p twice: only count first i where start hits p
      int dup = 0;
      for (int j = 0; j < i; j++) {
        int q2 = idx(c[0] - j * dirs[k][0], c[1] - j * dirs[k][1], c[2] - j * dirs[k][2]);
        if (q2 == q) { dup = 1; break; }
      }
      if (!dup) s += app(q, k);
    }
  return s;
}
static int total(void) { int s = 0; for (int p = 0; p < N; p++) for (int k = 0; k < ndir; k++) s += app(p, k); return s; }

int main(int argc, char **argv) {
  const char *word = argv[1];
  d = atoi(argv[2]);
  n[0] = atoi(argv[3]); n[1] = atoi(argv[4]); n[2] = d == 3 ? atoi(argv[5]) : 1;
  int a = d == 3 ? 6 : 5;
  long iters = atol(argv[a]); int restarts = atoi(argv[a + 1]); rs ^= (unsigned long long)atol(argv[a + 2]) * 2654435761ULL + 1;
  L = strlen(word); K = 0;
  for (int i = 0; i < L; i++) { w[i] = word[i] - 'A'; if (w[i] + 1 > K) K = w[i] + 1; }
  ndir = 0;
  for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
    if (d == 2 && z) continue;
    if (!x && !y && !z) continue;
    dirs[ndir][0] = x; dirs[ndir][1] = y; dirs[ndir][2] = z; ndir++;
  }
  N = n[0] * n[1] * n[2];
  g = malloc(N); best = malloc(N);
  int bestc = -1;
  for (int r = 0; r < restarts; r++) {
    for (int p = 0; p < N; p++) g[p] = rnd() % K;
    int cur = total();
    double T0 = 2.0, T1 = 0.05;
    for (long it = 0; it < iters; it++) {
      double T = T0 * pow(T1 / T0, (double)it / iters);
      int p = rnd() % N; int old = g[p]; int nw = rnd() % (K - 1); if (nw >= old) nw++;
      int before = local(p); g[p] = nw; int after = local(p);
      int delta = after - before;
      if (delta >= 0 || (rnd() % 1000000) / 1e6 < exp(delta / T)) cur += delta; else g[p] = old;
      if (cur > bestc) { bestc = cur; memcpy(best, g, N); }
    }
  }
  memcpy(g, best, N);
  int chk = total();
  printf("%s d=%d n=%dx%dx%d best=%d/%d = %.6f (check %d)\n", word, d, n[0], n[1], n[2], bestc, N, (double)bestc / N, chk);
  for (int x = 0; x < n[0]; x++) {
    for (int y = 0; y < n[1]; y++) {
      for (int z = 0; z < n[2]; z++) putchar('A' + best[(x * n[1] + y) * n[2] + z]);
      if (d == 3) putchar(' ');
    }
    putchar('\n');
  }
  return 0;
}
