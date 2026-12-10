// Minimum-density RAID-6 (MDS) bit-matrix code search, v2 (exhaustive, exact-cover row branching).
//
// Code: X_1 = I, X_i = P_i + e_{r_i,c_i} (i = 2..k). MDS iff all X_i and X_i + X_j invertible over GF(2).
// Facts used (all elementary, see RESULT.md):
//  (F1) X + I invertible with X = P + e_{rc}  =>  P is a single w-cycle  (rank(P+I) = w - #cycles(P)).
//       Conversely for a w-cycle P every extra bit gives X, X+I invertible.
//  (F2) X_i + X_j invertible => r_i != r_j and c_i != c_j (else a row/column sum argument gives singularity).
//       Hence the k-1 extra bits occupy distinct rows and distinct columns.
//  (F3) Symmetry: simultaneous conjugation X -> F X F^{-1} (F permutation) and transposition preserve
//       everything and fix I. The orbit label of (tau, r, c) is d = pos(c) - pos(r) mod w (pos along tau),
//       d in {0, 2, ..., w-1}. WLOG X_2 has the minimum label d0 among X_2..X_k and equals (sigma, 0, d0),
//       sigma = (0 1 ... w-1).
// Search: candidates = vertices with label >= d0 compatible with X_2. A code = clique of size k-2 among them.
// Branching: pick the unused extra-bit row with fewest candidates; branch on each of its candidates,
// plus (if slack allows) the branch "this row unused". Bounds: #rows available, #cols available.
// Every clique is generated exactly once per d0-normalisation (no duplicates from branching order).
//
// Usage: mdsearch2 w k mode [d0] [part nparts]
//   mode 0: stop at first code; mode 1: enumerate and print all codes found.
//   part/nparts: split the first-level branch (vertices of the first branching row) for parallel runs.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

typedef uint32_t row_t;
static int W, K, MODE, PART = 0, NPARTS = 1;
static int ncand;
static row_t *M;
static uint8_t *R, *C, *LAB;
static int *TID; static uint8_t *TP, *TPI; // tau id per cand; perm and inverse per tau
static long long nodes = 0, found = 0, tests = 0;
static int chosen[40];
static int r2, c2;
static time_t t0;


// Fast compatibility via the verified combinatorial criterion (see fastcompat_test.c):
// Q = tau_v^{-1} tau_u on rows; need <= 2 cycles; 2 cycles: rows in different cycles and
// columns (mapped by tau_u^{-1}) in different cycles; 1 cycle: columns on different arcs cut by the rows.
static int cache_u = -1, cache_v = -1, c_ncyc; static uint8_t c_cyc[32], c_pos[32];
static inline int compat(int u, int v) {
  if (R[u] == R[v] || C[u] == C[v]) return 0;
  tests++;
  int tu = TID[u], tv = TID[v];
  const uint8_t *pu = TP + (size_t)tu * W, *pvi = TPI + (size_t)tv * W, *pui = TPI + (size_t)tu * W;
  if (tu != cache_u || tv != cache_v) {
    cache_u = tu; cache_v = tv;
    uint32_t vis = 0; int nc = 0;
    for (int a = 0; a < W; a++) if (!(vis >> a & 1)) {
      int x = a, i = 0;
      do { vis |= 1u << x; c_cyc[x] = nc; c_pos[x] = i++; x = pvi[pu[x]]; } while (x != a);
      if (++nc > 2) break;
    }
    c_ncyc = nc;
  }
  if (c_ncyc > 2) return 0;
  int ru = R[u], rv = R[v], xu = pui[C[u]], xv = pui[C[v]];
  if (c_ncyc == 2) return c_cyc[ru] != c_cyc[rv] && c_cyc[xu] != c_cyc[xv];
  int p = c_pos[ru], len = (c_pos[rv] - p + W) % W;
  return (((c_pos[xu] - p + W) % W) < len) != (((c_pos[xv] - p + W) % W) < len);
}
static int rank_full2(const row_t *a, const row_t *b) {
  row_t m[32];
  for (int i = 0; i < W; i++) m[i] = a[i] ^ b[i];
  for (int col = 0; col < W; col++) {
    row_t bit = (row_t)1 << col; int p = -1;
    for (int i = col; i < W; i++) if (m[i] & bit) { p = i; break; }
    if (p < 0) return 0;
    row_t t = m[p]; m[p] = m[col]; m[col] = t;
    for (int i = col + 1; i < W; i++) if (m[i] & bit) m[i] ^= t;
  }
  return 1;
}

static void print_code(int depth) {
  printf("CODE w=%d k=%d :", W, depth + 2);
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

// ---------- bitset level ----------
typedef uint64_t bw_t;
// Constraint families: 0 = extra-bit row, 1 = extra-bit column, 2+a = value tau(a) (only for odd w:
// all pairwise ratios are w-cycles, hence fixed-point free, so members' tau(a) are pairwise distinct).
// In each family every member of a code lies in a different group (group = family*W + value).
static int NF; // number of families
static uint8_t *GID; // ncand * NF group values
static inline int gval(int v, int f) { return GID[(size_t)v * NF + f]; }
static int BN, BWORDS;
static int *BV;
static bw_t *ADJ;
static bw_t *GM[40 * 32];
static bw_t *STK;

static inline int pc_and(const bw_t *a, const bw_t *b) {
  int s = 0; for (int i = 0; i < BWORDS; i++) s += __builtin_popcountll(a[i] & b[i]); return s;
}

// choose branching group from counts; returns -1 to prune. *slack set if "group unused" branch needed.
static int choose(const int *cnt, int need, int *slack) {
  int bestg = -1, bestcnt = 1 << 30, tight = 0;
  int tg = -1, tcnt = 1 << 30;
  for (int f = 0; f < NF; f++) {
    int ne = 0, mg = -1, mc = 1 << 30;
    for (int x = 0; x < W; x++) { int c = cnt[f * W + x]; if (c) { ne++; if (c < mc) { mc = c; mg = f * W + x; } } }
    if (ne < need) return -1;
    if (ne == need) { tight = 1; if (mc < tcnt) { tcnt = mc; tg = mg; } }
    if (mc < bestcnt) { bestcnt = mc; bestg = mg; }
  }
  if (tight) { *slack = 0; return tg; }
  *slack = 1; return bestg;
}

static int bdfs(bw_t *cand, int depth, int need) {
  nodes++;
  if (need == 0) { found++; print_code(depth); return MODE == 0; }
  int cnt[40 * 32];
  for (int g = 0; g < NF * W; g++) cnt[g] = GM[g] ? pc_and(cand, GM[g]) : 0;
  int slack; int g = choose(cnt, need, &slack);
  if (g < 0) return 0;
  bw_t *GRP = GM[g];
  bw_t *nc = cand + BWORDS;
  for (int i = 0; i < BWORDS; i++) {
    bw_t x = cand[i] & GRP[i];
    while (x) {
      int b = i * 64 + __builtin_ctzll(x); x &= x - 1;
      const bw_t *ad = ADJ + (size_t)b * BWORDS;
      for (int j = 0; j < BWORDS; j++) nc[j] = cand[j] & ad[j];
      chosen[depth] = BV[b];
      if (bdfs(nc, depth + 1, need - 1)) return 1;
    }
  }
  if (slack) {
    for (int i = 0; i < BWORDS; i++) nc[i] = cand[i] & ~GRP[i];
    if (bdfs(nc, depth, need)) return 1;
  }
  return 0;
}

static int run_bitset(int *L, int n, int depth, int need) {
  BN = n; BWORDS = (n + 63) / 64;
  BV = L;
  ADJ = realloc(ADJ, sizeof(bw_t) * (size_t)BN * BWORDS);
  memset(ADJ, 0, sizeof(bw_t) * (size_t)BN * BWORDS);
  for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++)
    if (compat(L[j], L[i])) {
      ADJ[(size_t)i * BWORDS + j / 64] |= 1ULL << (j % 64);
      ADJ[(size_t)j * BWORDS + i / 64] |= 1ULL << (i % 64);
    }
  for (int g = 0; g < NF * W; g++) { GM[g] = realloc(GM[g], sizeof(bw_t) * BWORDS); memset(GM[g], 0, sizeof(bw_t) * BWORDS); }
  for (int i = 0; i < n; i++) for (int f = 0; f < NF; f++) GM[f * W + gval(L[i], f)][i / 64] |= 1ULL << (i % 64);
  STK = realloc(STK, sizeof(bw_t) * BWORDS * (NF * W + 2 * W + 6));
  memset(STK, 0, sizeof(bw_t) * BWORDS);
  for (int i = 0; i < n; i++) STK[i / 64] |= 1ULL << (i % 64);
  return bdfs(STK, depth, need);
}

#define BITSET_LIMIT 6000
static long long top_count = 0;

static int ldfs(int *L, int n, int depth, int need, int top) {
  nodes++;
  if (need == 0) { found++; print_code(depth); return MODE == 0; }
  if (n <= BITSET_LIMIT) { if (top && PART != 0) return 0; return run_bitset(L, n, depth, need); }
  int cnt[40 * 32]; memset(cnt, 0, sizeof(cnt));
  for (int i = 0; i < n; i++) for (int f = 0; f < NF; f++) cnt[f * W + gval(L[i], f)]++;
  int slack; int g = choose(cnt, need, &slack);
  if (g < 0) return 0;
  int gf = g / W, gx = g % W;
  int *L2 = malloc(sizeof(int) * n);
  int idx = 0;
  for (int i = 0; i < n; i++) {
    int v = L[i];
    if (gval(v, gf) != gx) continue;
    idx++;
    if (top && (idx % NPARTS) != PART) continue;
    int m = 0;
    for (int j = 0; j < n; j++) { int u = L[j]; if (gval(u, gf) != gx && compat(u, v)) L2[m++] = u; }
    chosen[depth] = v;
    int st = ldfs(L2, m, depth + 1, need - 1, 0);
    if (top) {
      top_count++;
      if (top_count % 50 == 0)
        fprintf(stderr, "  top %d/%d (family %d value %d) found=%lld nodes=%lld tests=%lld t=%lds\n", idx, cnt[g], gf, gx,
                found, nodes, tests, (long)(time(NULL) - t0));
    }
    if (st) { free(L2); return 1; }
  }
  int st = 0;
  if (slack) {
    int m = 0;
    for (int j = 0; j < n; j++) if (gval(L[j], gf) != gx) L2[m++] = L[j];
    st = ldfs(L2, m, depth, need, top);
  }
  free(L2);
  return st;
}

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

int main(int argc, char **argv) {
  if (argc < 4) { fprintf(stderr, "usage: mdsearch2 w k mode [d0|-1] [part nparts]\n"); return 1; }
  W = atoi(argv[1]); K = atoi(argv[2]); MODE = atoi(argv[3]);
  int d0only = argc > 4 ? atoi(argv[4]) : -1;
  if (argc > 6) { PART = atoi(argv[5]); NPARTS = atoi(argv[6]); }
  t0 = time(NULL);
  long long fact = 1; for (int i = 2; i < W; i++) fact *= i;
  cycles = malloc(sizeof(int) * W * fact);
  perm[0] = 0; ncycles = 0; gen(1, 1);
  size_t maxc = (size_t)ncycles * W * W;
  M = malloc(sizeof(row_t) * W * maxc);
  R = malloc(maxc); C = malloc(maxc); LAB = malloc(maxc); TID = malloc(sizeof(int) * maxc);
  TP = malloc((size_t)ncycles * W); TPI = malloc((size_t)ncycles * W);
  ncand = 0;
  for (int t = 0; t < ncycles; t++) {
    int *tau = cycles + (size_t)t * W;
    int pos[32]; int a = 0; for (int i = 0; i < W; i++) { pos[a] = i; a = tau[a]; }
    for (int q = 0; q < W; q++) { TP[(size_t)t * W + q] = tau[q]; TPI[(size_t)t * W + tau[q]] = q; }
    for (int r = 0; r < W; r++) for (int c = 0; c < W; c++) {
      if (tau[r] == c) continue;
      row_t *mm = M + (size_t)ncand * W;
      for (int q = 0; q < W; q++) mm[q] = (row_t)1 << tau[q];
      mm[r] ^= (row_t)1 << c;
      TID[ncand] = t; R[ncand] = r; C[ncand] = c; LAB[ncand] = (pos[c] - pos[r] + W) % W;
      ncand++;
    }
  }
  NF = (W % 2 == 1) ? 2 + W : 2;
  GID = malloc((size_t)ncand * NF);
  for (int v = 0; v < ncand; v++) {
    GID[(size_t)v * NF] = R[v]; GID[(size_t)v * NF + 1] = C[v];
    if (NF > 2) for (int a2 = 0; a2 < W; a2++) GID[(size_t)v * NF + 2 + a2] = TP[(size_t)TID[v] * W + a2];
  }
  fprintf(stderr, "w=%d k=%d cycles=%d vertices=%d families=%d part %d/%d\n", W, K, ncycles, ncand, NF, PART, NPARTS);
  int *L = malloc(sizeof(int) * ncand);
  row_t X2[32];
  for (int d0 = 0; d0 < W; d0++) {
    if (d0 == 1) continue;
    if (d0only >= 0 && d0 != d0only) continue;
    for (int a = 0; a < W; a++) X2[a] = (row_t)1 << ((a + 1) % W);
    r2 = 0; c2 = d0; X2[0] ^= (row_t)1 << d0;
    int n = 0;
    for (int u = 0; u < ncand; u++) {
      if (LAB[u] < d0) continue;
      if (R[u] == r2 || C[u] == c2) continue;
      if (rank_full2(X2, M + (size_t)u * W)) L[n++] = u;
    }
    long long f0 = found, n0 = nodes;
    fprintf(stderr, "d0=%d candidates=%d\n", d0, n);
    int stop = ldfs(L, n, 0, K - 2, 1);
    fprintf(stderr, "d0=%d done: codes=%lld nodes=%lld t=%lds\n", d0, found - f0, nodes - n0, (long)(time(NULL) - t0));
    printf("D0DONE w=%d k=%d d0=%d part=%d/%d codes=%lld\n", W, K, d0, PART, NPARTS, found - f0);
    if (stop && MODE == 0) break;
  }
  printf("TOTAL w=%d k=%d mode=%d d0=%d part=%d/%d found=%lld nodes=%lld tests=%lld time=%lds\n", W, K, MODE, d0only,
         PART, NPARTS, found, nodes, tests, (long)(time(NULL) - t0));
  return 0;
}
