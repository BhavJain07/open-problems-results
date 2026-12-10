// Minimum-density RAID-6 (MDS) bit-matrix code search.
// Code: X_1 = I, X_i = P_i + e_{r_i,c_i} (i>=2). MDS iff all X_i, X_i+X_j invertible over GF(2).
// Lemma: X_i + I invertible => P_i is a single w-cycle (rank(P+I) = w - #cycles(P), rank-1 update).
// So vertices = (w-cycle tau, extra bit (r,c) with c != tau(r)).
// Orbit label under simultaneous conjugation (and transpose): d = pos(c)-pos(r) mod w, pos = position along tau.
// Symmetry breaking: X_2 has the minimum label d0 among X_2..X_k, and is normalised to (sigma, 0, d0),
// sigma = (0 1 ... w-1). The remaining members are taken in increasing candidate index.
// Usage: mdsearch w k [mode] [d0only]
//   mode 0: find first code for each d0 and stop;  mode 1: enumerate all, print all codes found (raw).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef uint32_t row_t;
static int W, K, MODE;
static int ncand;
static row_t *M;      // ncand * W rows
static uint8_t *R, *C, *LAB; // extra row/col, label
static long long nodes = 0, found = 0;

static int rank_full(const row_t *a, const row_t *b) {
  row_t m[32];
  for (int i = 0; i < W; i++) m[i] = a[i] ^ b[i];
  for (int col = 0; col < W; col++) {
    row_t bit = (row_t)1 << col;
    int p = -1;
    for (int i = col; i < W; i++) if (m[i] & bit) { p = i; break; }
    if (p < 0) return 0;
    row_t t = m[p]; m[p] = m[col]; m[col] = t;
    for (int i = col + 1; i < W; i++) if (m[i] & bit) m[i] ^= t;
  }
  return 1;
}

static void make_matrix(const int *tau, int r, int c, row_t *out) {
  for (int a = 0; a < W; a++) out[a] = (row_t)1 << tau[a];
  out[r] ^= (row_t)1 << c;
}

// enumerate all w-cycles: cycle order 0, p1, ..., p_{w-1}
static int perm[32];
static int *cycles; static int ncycles;
static void gen(int depth, int used) {
  if (depth == W) {
    int *t = cycles + (size_t)ncycles * W;
    for (int i = 0; i < W; i++) t[perm[i]] = perm[(i + 1) % W];
    ncycles++; return;
  }
  for (int v = 1; v < W; v++) if (!(used >> v & 1)) { perm[depth] = v; gen(depth + 1, used | 1 << v); }
}

static int chosen[40];
static row_t X2[32];
static int r2, c2;

static void print_code(int depth) {
  printf("CODE w=%d k=%d :", W, depth + 2);
  // X_2
  printf(" [");
  for (int a = 0; a < W; a++) printf("%d%s", (a + 1) % W, a < W - 1 ? "," : "");
  printf(";%d,%d]", r2, c2);
  for (int i = 0; i < depth; i++) {
    int v = chosen[i];
    printf(" [");
    for (int a = 0; a < W; a++) {
      row_t x = M[(size_t)v * W + a]; if (a == R[v]) x ^= (row_t)1 << C[v];
      printf("%d%s", __builtin_ctz(x), a < W - 1 ? "," : "");
    }
    printf(";%d,%d]", R[v], C[v]);
  }
  printf("\n"); fflush(stdout);
}

static int dfs(int *L, int n, int depth) {
  // depth = number of members chosen beyond X_2; code size = depth + 2
  nodes++;
  if (depth + 2 >= K) { found++; print_code(depth); return MODE == 0; }
  if (depth + 2 + n < K) return 0;
  int *L2 = malloc(sizeof(int) * (n ? n : 1));
  for (int i = 0; i < n; i++) {
    if (depth + 2 + (n - i) < K) break;
    int v = L[i];
    const row_t *mv = M + (size_t)v * W;
    int m = 0;
    for (int j = i + 1; j < n; j++) {
      int u = L[j];
      if (R[u] == R[v] || C[u] == C[v]) continue;
      if (rank_full(mv, M + (size_t)u * W)) L2[m++] = u;
    }
    chosen[depth] = v;
    if (dfs(L2, m, depth + 1)) { free(L2); return 1; }
  }
  free(L2);
  return 0;
}

int main(int argc, char **argv) {
  W = atoi(argv[1]); K = atoi(argv[2]); MODE = argc > 3 ? atoi(argv[3]) : 0;
  int d0only = argc > 4 ? atoi(argv[4]) : -1;
  long long fact = 1; for (int i = 2; i < W; i++) fact *= i;
  cycles = malloc(sizeof(int) * W * fact);
  perm[0] = 0; ncycles = 0; gen(1, 1);
  size_t maxc = (size_t)ncycles * W * W;
  M = malloc(sizeof(row_t) * W * maxc);
  R = malloc(maxc); C = malloc(maxc); LAB = malloc(maxc);
  int I_[32]; for (int i = 0; i < W; i++) I_[i] = i;
  row_t Irow[32]; for (int i = 0; i < W; i++) Irow[i] = (row_t)1 << i;
  ncand = 0;
  for (int t = 0; t < ncycles; t++) {
    int *tau = cycles + (size_t)t * W;
    int pos[32]; int a = 0; for (int i = 0; i < W; i++) { pos[a] = i; a = tau[a]; }
    for (int r = 0; r < W; r++) for (int c = 0; c < W; c++) {
      if (tau[r] == c) continue;
      row_t *mm = M + (size_t)ncand * W;
      make_matrix(tau, r, c, mm);
      if (!rank_full(mm, Irow)) { fprintf(stderr, "lemma violated?\n"); exit(1); }
      R[ncand] = r; C[ncand] = c; LAB[ncand] = (pos[c] - pos[r] + W) % W;
      ncand++;
    }
  }
  (void)I_;
  fprintf(stderr, "w=%d cycles=%d vertices=%d\n", W, ncycles, ncand);
  int *L = malloc(sizeof(int) * ncand);
  for (int d0 = 0; d0 < W; d0++) {
    if (d0 == 1) continue;
    if (d0only >= 0 && d0 != d0only) continue;
    int sig[32]; for (int a = 0; a < W; a++) sig[a] = (a + 1) % W;
    r2 = 0; c2 = d0; make_matrix(sig, 0, d0, X2);
    int n = 0;
    for (int u = 0; u < ncand; u++) {
      if (LAB[u] < d0) continue;
      if (R[u] == r2 || C[u] == c2) continue;
      if (rank_full(X2, M + (size_t)u * W)) L[n++] = u;
    }
    long long f0 = found, n0 = nodes;
    fprintf(stderr, "d0=%d candidates=%d\n", d0, n);
    int stop = MODE == 2 ? 0 : dfs(L, n, 0);
    fprintf(stderr, "d0=%d done: codes=%lld nodes=%lld\n", d0, found - f0, nodes - n0);
    if (stop && MODE == 0) break;
  }
  printf("TOTAL w=%d k=%d found=%lld nodes=%lld\n", W, K, found, nodes);
  return 0;
}
