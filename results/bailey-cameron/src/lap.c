/* lap.c -- floating-point screening of (multi)graphs for Bailey-Cameron Q5.1-5.3.
 * Reads graph6 lines or multig -T lines on stdin.
 * Usage: lap MODE
 *   q51   : print graphs where no diameter pair attains max effective resistance
 *   opt   : track A-, D-, E-optimal graphs of the input class; for each optimum test Q5.2
 *   q53   : (regular input) track A-optimum and lexicographically earliest walk sequence
 * All results are screening only; certificates are re-checked in exact arithmetic (verify.py).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define MAXN 20
typedef long double ld;
static int n;
static int A[MAXN][MAXN];
static char line[4096];

static int parse(void) {
  memset(A, 0, sizeof A);
  if (line[0] >= '0' && line[0] <= '9') {
    char *p = line; int ne, i;
    n = strtol(p, &p, 10); ne = strtol(p, &p, 10);
    for (i = 0; i < ne; i++) {
      int a = strtol(p, &p, 10), b = strtol(p, &p, 10), m = strtol(p, &p, 10);
      A[a][b] += m; A[b][a] += m;
    }
    return 1;
  } else {
    char *p = line; int i, j, k = 0, x = 0;
    if (*p == '>' ) return 0;
    n = *p++ - 63;
    for (j = 1; j < n; j++)
      for (i = 0; i < j; i++) {
        if (k == 0) { x = *p++ - 63; k = 6; }
        k--;
        if ((x >> k) & 1) { A[i][j] = A[j][i] = 1; }
      }
    return 1;
  }
}

static ld R[MAXN][MAXN];
static int D[MAXN][MAXN];
static ld tau, sumR;

/* returns 0 if disconnected */
static int compute(void) {
  ld M[MAXN][2 * MAXN];
  int i, j, k;
  for (i = 0; i < n; i++) {
    int deg = 0;
    for (j = 0; j < n; j++) deg += A[i][j];
    for (j = 0; j < n; j++) {
      M[i][j] = (i == j ? deg : -A[i][j]) + 1.0L / n;
      M[i][n + j] = (i == j);
    }
  }
  ld det = 1;
  for (k = 0; k < n; k++) {
    int piv = k; ld best = fabsl(M[k][k]);
    for (i = k + 1; i < n; i++) if (fabsl(M[i][k]) > best) { best = fabsl(M[i][k]); piv = i; }
    if (best < 1e-12L) return 0;
    if (piv != k) { for (j = 0; j < 2 * n; j++) { ld t = M[k][j]; M[k][j] = M[piv][j]; M[piv][j] = t; } det = -det; }
    ld p = M[k][k]; det *= p;
    for (j = 0; j < 2 * n; j++) M[k][j] /= p;
    for (i = 0; i < n; i++) if (i != k && M[i][k] != 0) {
      ld f = M[i][k];
      for (j = 0; j < 2 * n; j++) M[i][j] -= f * M[k][j];
    }
  }
  tau = det / n;
  sumR = 0;
  for (i = 0; i < n; i++) for (j = 0; j < n; j++) {
    R[i][j] = M[i][n + i] + M[j][n + j] - 2 * M[i][n + j];
    if (i < j) sumR += R[i][j];
  }
  /* BFS distances */
  for (i = 0; i < n; i++) {
    int q[MAXN], h = 0, t = 0;
    for (j = 0; j < n; j++) D[i][j] = -1;
    D[i][i] = 0; q[t++] = i;
    while (h < t) { int u = q[h++]; for (j = 0; j < n; j++) if (A[u][j] && D[i][j] < 0) { D[i][j] = D[i][u] + 1; q[t++] = j; } }
    if (t < n) return 0;
  }
  return 1;
}

/* algebraic connectivity by Jacobi */
static ld lambda2(void) {
  ld a[MAXN][MAXN]; int i, j, p, q, sweep;
  for (i = 0; i < n; i++) { int d = 0; for (j = 0; j < n; j++) d += A[i][j]; for (j = 0; j < n; j++) a[i][j] = (i == j) ? d : -A[i][j]; }
  for (sweep = 0; sweep < 100; sweep++) {
    ld off = 0;
    for (p = 0; p < n; p++) for (q = p + 1; q < n; q++) off += a[p][q] * a[p][q];
    if (off < 1e-30L) break;
    for (p = 0; p < n; p++) for (q = p + 1; q < n; q++) {
      if (fabsl(a[p][q]) < 1e-300L) continue;
      ld theta = (a[q][q] - a[p][p]) / (2 * a[p][q]);
      ld t = (theta >= 0 ? 1 : -1) / (fabsl(theta) + sqrtl(theta * theta + 1));
      ld c = 1 / sqrtl(t * t + 1), s = t * c;
      for (int k = 0; k < n; k++) { ld akp = a[k][p], akq = a[k][q]; a[k][p] = c * akp - s * akq; a[k][q] = s * akp + c * akq; }
      for (int k = 0; k < n; k++) { ld apk = a[p][k], aqk = a[q][k]; a[p][k] = c * apk - s * aqk; a[q][k] = s * apk + c * aqk; }
    }
  }
  ld ev[MAXN]; for (i = 0; i < n; i++) ev[i] = a[i][i];
  /* second smallest */
  ld m1 = 1e30L, m2 = 1e30L;
  for (i = 0; i < n; i++) { if (ev[i] < m1) { m2 = m1; m1 = ev[i]; } else if (ev[i] < m2) m2 = ev[i]; }
  return m2;
}

#define EPS 1e-9L
#define MAXKEEP 64
typedef struct { ld val; int cnt; char g[MAXKEEP][512]; } Best;
static void keep(Best *b, ld v, int better_is_low) {
  ld s = better_is_low ? v : -v, bs = better_is_low ? b->val : -b->val;
  if (b->cnt == 0 || s < bs - EPS) { b->val = v; b->cnt = 0; }
  else if (s > bs + EPS) return;
  if (b->cnt < MAXKEEP) { strncpy(b->g[b->cnt], line, 511); b->g[b->cnt][511] = 0; }
  b->cnt++;
}

/* Q5.2 check on current graph: returns bitmask: 1 = concurrence monotonicity fails, 2 = distance monotonicity fails (only meaningful if RGD) , 4 = graph is RGD */
static int q52(void) {
  int i, j, res = 0;
  /* concurrence: for each level, max R among pairs with lambda=l must be < min R among pairs with lambda<l */
  int maxl = 0; for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) if (A[i][j] > maxl) maxl = A[i][j];
  ld mxR[64], mnR[64]; int has[64] = {0};
  int maxd = 0;
  for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) if (D[i][j] > maxd) maxd = D[i][j];
  for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) {
    int l = A[i][j];
    if (!has[l]) { has[l] = 1; mxR[l] = mnR[l] = R[i][j]; }
    else { if (R[i][j] > mxR[l]) mxR[l] = R[i][j]; if (R[i][j] < mnR[l]) mnR[l] = R[i][j]; }
  }
  for (int l1 = 0; l1 <= maxl; l1++) for (int l2 = l1 + 1; l2 <= maxl; l2++)
    if (has[l1] && has[l2]) { if (mxR[l2] > mnR[l1] + EPS) res |= 1; else if (!(mxR[l2] < mnR[l1] - EPS)) res |= 8; }
  /* RGD? */
  int deg0 = -1, rgd = 1, minl = 1 << 30, mxl = 0;
  for (i = 0; i < n; i++) { int d = 0; for (j = 0; j < n; j++) d += A[i][j]; if (deg0 < 0) deg0 = d; else if (d != deg0) rgd = 0; }
  for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) { if (A[i][j] < minl) minl = A[i][j]; if (A[i][j] > mxl) mxl = A[i][j]; }
  if (mxl - minl > 1) rgd = 0;
  if (rgd) {
    res |= 4;
    ld dmx[64], dmn[64]; int dh[64] = {0};
    for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) {
      int d = D[i][j];
      if (!dh[d]) { dh[d] = 1; dmx[d] = dmn[d] = R[i][j]; }
      else { if (R[i][j] > dmx[d]) dmx[d] = R[i][j]; if (R[i][j] < dmn[d]) dmn[d] = R[i][j]; }
    }
    for (int d1 = 1; d1 <= maxd; d1++) for (int d2 = d1 + 1; d2 <= maxd; d2++)
      if (dh[d1] && dh[d2]) { if (dmx[d1] > dmn[d2] + EPS) res |= 2; else if (!(dmx[d1] < dmn[d2] - EPS)) res |= 16; }
  }
  return res;
}

static void walks(long long *W, int upto) {
  long long P[MAXN][MAXN], Q[MAXN][MAXN]; int i, j, k, m;
  for (i = 0; i < n; i++) for (j = 0; j < n; j++) P[i][j] = A[i][j];
  for (m = 2; m <= upto; m++) {
    for (i = 0; i < n; i++) for (j = 0; j < n; j++) { long long s = 0; for (k = 0; k < n; k++) s += P[i][k] * A[k][j]; Q[i][j] = s; }
    memcpy(P, Q, sizeof P);
    long long t = 0; for (i = 0; i < n; i++) t += P[i][i];
    W[m] = t;
  }
}

int main(int argc, char **argv) {
  const char *mode = argc > 1 ? argv[1] : "q51";
  long long count = 0, conn = 0, hits = 0;
  Best bA = {0}, bD = {0}, bE = {0};
  long long bestW[MAXN + 2]; char bestWg[MAXKEEP][512]; int bestWc = 0; int haveW = 0;
  while (fgets(line, sizeof line, stdin)) {
    size_t L = strlen(line); while (L && (line[L - 1] == '\n' || line[L - 1] == '\r')) line[--L] = 0;
    if (!L || !parse()) continue;
    count++;
    if (!compute()) continue;
    conn++;
    if (!strcmp(mode, "q51")) {
      int i, j, maxd = 0; ld maxR = 0, maxRdiam = 0;
      for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) { if (D[i][j] > maxd) maxd = D[i][j]; if (R[i][j] > maxR) maxR = R[i][j]; }
      for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) if (D[i][j] == maxd && R[i][j] > maxRdiam) maxRdiam = R[i][j];
      if (maxRdiam < maxR - EPS) { hits++; printf("%s  maxR=%.12Lf maxRdiam=%.12Lf diam=%d\n", line, maxR, maxRdiam, maxd); fflush(stdout); }
    } else if (!strcmp(mode, "dump")) {
      printf("%.15Lf %.3Lf %s\n", sumR, tau, line);
    } else if (!strcmp(mode, "opt")) {
      keep(&bA, sumR, 1);
      keep(&bD, tau, 0);
      keep(&bE, lambda2(), 0);
    } else if (!strcmp(mode, "q53")) {
      keep(&bA, sumR, 1);
      long long W[MAXN + 2]; walks(W, n);
      int cmp = 0;
      if (haveW) for (int m = 2; m <= n && !cmp; m++) cmp = (W[m] < bestW[m]) ? -1 : (W[m] > bestW[m]) ? 1 : 0;
      if (!haveW || cmp < 0) { haveW = 1; memcpy(bestW, W, sizeof W); bestWc = 0; }
      if (!haveW || cmp <= 0) { if (bestWc < MAXKEEP) { strncpy(bestWg[bestWc], line, 511); bestWg[bestWc][511] = 0; } bestWc++; }
    }
  }
  fprintf(stderr, "read=%lld connected=%lld hits=%lld\n", count, conn, hits);
  if (!strcmp(mode, "opt") || !strcmp(mode, "q53")) {
    Best *bs[3] = {&bA, &bD, &bE}; const char *nm[3] = {"A(sumR)", "D(tau)", "E(lambda2)"};
    int nb = !strcmp(mode, "opt") ? 3 : 1;
    for (int t = 0; t < nb; t++) {
      printf("%s best=%.12Lf count=%d\n", nm[t], bs[t]->val, bs[t]->cnt);
      for (int k = 0; k < bs[t]->cnt && k < MAXKEEP; k++) {
        strcpy(line, bs[t]->g[k]); parse(); compute();
        int f = q52();
        printf("  %s  q52conc=%s rgd=%d q52dist=%s\n", line, (f & 1) ? "FAIL" : (f & 8) ? "TIE" : "ok", (f & 4) ? 1 : 0, (f & 4) ? ((f & 2) ? "FAIL" : (f & 16) ? "TIE" : "ok") : "-");
      }
    }
    if (!strcmp(mode, "q53")) {
      printf("earliest W:"); for (int m = 2; m <= n; m++) printf(" %lld", bestW[m]); printf(" count=%d\n", bestWc);
      for (int k = 0; k < bestWc && k < MAXKEEP; k++) { strcpy(line, bestWg[k]); parse(); compute(); printf("  %s sumR=%.12Lf\n", line, sumR); }
    }
  }
  return 0;
}
