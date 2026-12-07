/* regsearch.c -- simulated-annealing search for r-regular simple graphs on n vertices
 * minimising the A-criterion (sum of effective resistances), via degree-preserving edge switches.
 * Usage: regsearch n r iters restarts seed target
 * Prints any graph (graph6) with sumR < target - 1e-9, and the best found.
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define MAXN 128
static int n, r;
static unsigned char A[MAXN][MAXN];
static double M[MAXN][2 * MAXN];

static double sumR(void) {
  int i, j, k;
  for (i = 0; i < n; i++) for (j = 0; j < n; j++) { M[i][j] = (i == j ? r : -(double)A[i][j]) + 1.0 / n; }
  /* tr((L+J/n)^{-1}) - 1 = tr L^+ ; sumR = n tr L^+ . Use Cholesky (SPD). */
  static double Lc[MAXN][MAXN];
  for (i = 0; i < n; i++) for (j = 0; j <= i; j++) {
    double s = M[i][j];
    for (k = 0; k < j; k++) s -= Lc[i][k] * Lc[j][k];
    if (i == j) { if (s <= 1e-12) return 1e30; Lc[i][i] = sqrt(s); } else Lc[i][j] = s / Lc[j][j];
  }
  /* trace of inverse = sum of squared entries of Lc^{-1} */
  static double Y[MAXN][MAXN]; double tr = 0;
  for (j = 0; j < n; j++) {
    for (i = 0; i < n; i++) {
      double s = (i == j);
      for (k = j; k < i; k++) s -= Lc[i][k] * Y[k][j];
      Y[i][j] = (i < j) ? 0 : s / Lc[i][i];
      if (i >= j) tr += Y[i][j] * Y[i][j];
    }
  }
  return n * (tr - 1);
}

static void g6(char *out) {
  int k = 0, x = 0, p = 0; if (n <= 62) out[p++] = 63 + n; else { out[p++] = 126; out[p++] = 63 + ((n >> 12) & 63); out[p++] = 63 + ((n >> 6) & 63); out[p++] = 63 + (n & 63); }
  for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) { x = (x << 1) | A[i][j]; if (++k == 6) { out[p++] = 63 + x; k = 0; x = 0; } }
  if (k) { x <<= (6 - k); out[p++] = 63 + x; }
  out[p] = 0;
}

static unsigned long long rs;
static unsigned long long rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

static int randreg(void) { /* pairing model with retries */
  int pts[MAXN * MAXN], tries;
  for (tries = 0; tries < 100000; tries++) {
    memset(A, 0, sizeof A);
    int m = 0; for (int i = 0; i < n; i++) for (int k = 0; k < r; k++) pts[m++] = i;
    int ok = 1;
    for (int i = m - 1; i > 0; i--) { int j = rnd() % (i + 1); int t = pts[i]; pts[i] = pts[j]; pts[j] = t; }
    for (int i = 0; i < m; i += 2) { int a = pts[i], b = pts[i + 1]; if (a == b || A[a][b]) { ok = 0; break; } A[a][b] = A[b][a] = 1; }
    if (ok) return 1;
  }
  return 0;
}

int main(int argc, char **argv) {
  n = atoi(argv[1]); r = atoi(argv[2]);
  long iters = atol(argv[3]); int restarts = atoi(argv[4]); rs = 0x9E3779B97F4A7C15ULL ^ atol(argv[5]);
  double target = atof(argv[6]);
  double gbest = 1e30; static char gb[8192];
  for (int rr = 0; rr < restarts; rr++) {
    if (!randreg()) { /* circulant start, then random switches */
      memset(A, 0, sizeof A);
      for (int i = 0; i < n; i++) { for (int k = 1; k <= r / 2; k++) { int j = (i + k) % n; A[i][j] = A[j][i] = 1; } if (r % 2) { int j = (i + n / 2) % n; A[i][j] = A[j][i] = 1; } }
      for (long s2 = 0; s2 < 20L * n * r; s2++) {
        int a = rnd() % n, c = rnd() % n, b, d, nb[MAXN], k = 0;
        for (int j = 0; j < n; j++) if (A[a][j]) nb[k++] = j; b = nb[rnd() % k];
        k = 0; for (int j = 0; j < n; j++) if (A[c][j]) nb[k++] = j; d = nb[rnd() % k];
        if (a == c || a == d || b == c || b == d || A[a][c] || A[b][d]) continue;
        A[a][b] = A[b][a] = A[c][d] = A[d][c] = 0; A[a][c] = A[c][a] = A[b][d] = A[d][b] = 1;
      }
    }
    double cur = sumR(), best = cur, T0 = 0.02 * cur / n;
    for (long it = 0; it < iters; it++) {
      double T = T0 * (1.0 - (double)it / iters) + 1e-9;
      int a = rnd() % n, b, c = rnd() % n, d;
      /* pick neighbours */
      int nb[MAXN], k = 0; for (int j = 0; j < n; j++) if (A[a][j]) nb[k++] = j; b = nb[rnd() % k];
      k = 0; for (int j = 0; j < n; j++) if (A[c][j]) nb[k++] = j; d = nb[rnd() % k];
      if (a == c || a == d || b == c || b == d || A[a][c] || A[b][d]) continue;
      A[a][b] = A[b][a] = A[c][d] = A[d][c] = 0; A[a][c] = A[c][a] = A[b][d] = A[d][b] = 1;
      double nv = sumR();
      if (nv <= cur || exp((cur - nv) / T) > (double)(rnd() % 1000000) / 1e6) {
        cur = nv;
        if (cur < best - 1e-12) best = cur;
        if (cur < gbest - 1e-12) { gbest = cur; g6(gb); }
      } else { A[a][c] = A[c][a] = A[b][d] = A[d][b] = 0; A[a][b] = A[b][a] = A[c][d] = A[d][c] = 1; }
    }
    if (best < target - 1e-9) { printf("restart %d best %.10f BELOW TARGET\n", rr, best); }
    fflush(stdout);
  }
  printf("global best %.12f %s\n", gbest, gb);
  return 0;
}
