// Two-stage exhaustive search for minimum-density RAID-6 codes.
// Stage 1 (permutation level): every member perm is a w-cycle (F1); pairwise ratios tau_j^{-1} tau_i have
//   <= 2 cycles (rank argument), and by parity exactly 1 cycle (w odd) or exactly 2 cycles (w even).
//   WLOG (conjugation) one member's perm is sigma = (0 1 ... w-1). We enumerate all sets
//   {sigma, tau_3, ..., tau_k} of w-cycles with all pairwise ratios (incl. with I and sigma) having <= 2 cycles,
//   as cliques with sigma < tau_3 < ... (index order). Rotations sigma^t (centraliser of sigma) give
//   further symmetry: we keep only cliques that are lexicographically minimal under the w rotations
//   (each rotation maps the set {sigma, tau_i} to {sigma, rotated tau_i}), and also under re-anchoring is NOT
//   used (any member could be sigma) -- this only causes duplicates, never misses.
// Stage 2 (bits): for each perm clique, assign extra bits (r_i, c_i) (c_i != tau_i(r_i)) with distinct
//   rows, distinct columns and the verified pairwise invertibility criterion; X+I is automatic.
// Usage: twostage w k [maxprint] [stage1only]
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
static int W, K, maxprint = 20, stage1only = 0;
typedef uint64_t bw_t;
static int NP; static uint8_t *PP;      // candidate perms
static int BW; static bw_t *ADJ;
static long long cliques = 0, codes = 0, cliques_with_code = 0;
static time_t t0;

static int ncyc_ratio(const uint8_t *tu, const uint8_t *tv) { // cycles of tv^{-1} tu
  int inv[32]; for (int a = 0; a < W; a++) inv[tv[a]] = a;
  uint32_t vis = 0; int nc = 0;
  for (int a = 0; a < W; a++) if (!(vis >> a & 1)) { int x = a; do { vis |= 1u << x; x = inv[tu[x]]; } while (x != a); nc++; }
  return nc;
}
static int crit(const uint8_t *tu, const uint8_t *tv, int ru, int cu, int rv, int cv) {
  if (ru == rv || cu == cv) return 0;
  int tvinv[32], tuinv[32], cyc[32], pos[32], ncyc = 0;
  for (int a = 0; a < W; a++) { tvinv[tv[a]] = a; tuinv[tu[a]] = a; cyc[a] = -1; }
  for (int a = 0; a < W; a++) if (cyc[a] < 0) {
    int x = a, i = 0; do { cyc[x] = ncyc; pos[x] = i++; x = tvinv[tu[x]]; } while (x != a);
    if (++ncyc > 2) return 0;
  }
  if (ncyc == 2) return cyc[ru] != cyc[rv] && cyc[tuinv[cu]] != cyc[tuinv[cv]];
  int p = pos[ru], q = pos[rv], len = (q - p + W) % W;
  int su = pos[tuinv[cu]], sv = pos[tuinv[cv]];
  return ((su - p + W) % W < len) != ((sv - p + W) % W < len);
}

static uint8_t SIG[32];
static int mem[40]; static int nmem;          // perm indices of members beyond sigma
static const uint8_t *MP[40];                  // member perms (0 = sigma)
static int br[40], bc[40];
static long long codes_this;

static void print_code(void) {
  printf("CODE w=%d k=%d :", W, K);
  for (int i = 0; i < K - 1; i++) {
    printf(" [");
    for (int a = 0; a < W; a++) printf("%d%s", MP[i][a], a < W - 1 ? "," : "");
    printf(";%d,%d]", br[i], bc[i]);
  }
  printf("\n"); fflush(stdout);
}

static int bits_dfs(int i, uint32_t rows, uint32_t cols) {
  if (i == K - 1) { codes++; codes_this++; if (codes <= maxprint) print_code(); return 1; }
  int any = 0;
  for (int r = 0; r < W; r++) if (!(rows >> r & 1)) for (int c = 0; c < W; c++) {
    if (cols >> c & 1 || MP[i][r] == c) continue;
    int ok = 1;
    for (int j = 0; j < i && ok; j++) if (!crit(MP[i], MP[j], r, c, br[j], bc[j])) ok = 0;
    if (!ok) continue;
    br[i] = r; bc[i] = c;
    any |= bits_dfs(i + 1, rows | 1u << r, cols | 1u << c);
    if (any && maxprint == 0) return 1; // existence only
  }
  return any;
}

static FILE *DUMPF = NULL;
static void handle_clique(void) {
  cliques++;
  if (DUMPF) {
    for (int i = 0; i < nmem; i++) { const uint8_t *p = PP + (size_t)mem[i] * W;
      for (int a = 0; a < W; a++) fprintf(DUMPF, "%d%c", p[a], a < W - 1 ? ',' : (i < nmem - 1 ? ' ' : '\n')); }
  }
  if (stage1only) return;
  MP[0] = SIG;
  for (int i = 0; i < nmem; i++) MP[i + 1] = PP + (size_t)mem[i] * W;
  codes_this = 0;
  if (bits_dfs(0, 0, 0)) cliques_with_code++;
}

static bw_t *STK;
static void clique(bw_t *cand, int start, int need) {
  if (need == 0) { handle_clique(); return; }
  bw_t *nc = cand + BW;
  for (int i = start; i < NP; i++) {
    if (!(cand[i / 64] >> (i % 64) & 1)) continue;
    int cnt = 0;
    for (int j = 0; j < BW; j++) { nc[j] = cand[j] & ADJ[(size_t)i * BW + j]; }
    // only later vertices
    for (int j = 0; j <= i / 64; j++) nc[j] &= (j < i / 64) ? 0 : ~((2ULL << (i % 64)) - 1);
    for (int j = 0; j < BW; j++) cnt += __builtin_popcountll(nc[j]);
    if (cnt < need - 1) continue;
    mem[nmem++] = i;
    clique(nc, i + 1, need - 1);
    nmem--;
  }
}


// Exact-cover stage 1 for odd w and k = w: the k perms (I, sigma, tau_3..tau_k) are the rows of a Latin square
// (pairwise ratios fixed-point-free), so each cell (a, b) with b != a, a+1 is covered by exactly one tau_i, i>=3.
static bw_t *CELL[32 * 32]; static int ncell; static int cellid[32][32];
static long long xnodes = 0;
static void xcover(bw_t *cand, uint64_t *covered, int need) {
  xnodes++;
  if (need == 0) { handle_clique(); return; }
  int best = -1, bestc = 1 << 30;
  for (int c = 0; c < ncell; c++) {
    if (covered[c / 64] >> (c % 64) & 1) continue;
    int q = 0; for (int j = 0; j < BW; j++) q += __builtin_popcountll(cand[j] & CELL[c][j]);
    if (q < bestc) { bestc = q; best = c; if (q == 0) return; }
  }
  bw_t *nc = cand + BW;
  for (int j = 0; j < BW; j++) {
    bw_t x = cand[j] & CELL[best][j];
    while (x) {
      int i = j * 64 + __builtin_ctzll(x); x &= x - 1;
      for (int t = 0; t < BW; t++) nc[t] = cand[t] & ADJ[(size_t)i * BW + t];
      uint64_t cov2[16]; memcpy(cov2, covered, sizeof(cov2));
      const uint8_t *p = PP + (size_t)i * W;
      for (int a = 0; a < W; a++) { int c = cellid[a][p[a]]; cov2[c / 64] |= 1ULL << (c % 64); }
      mem[nmem++] = i;
      xcover(nc, cov2, need - 1);
      nmem--;
      if (need >= K - 3) fprintf(stderr, "  depth %d branch done (cell %d, %d options) cliques=%lld codes=%lld xnodes=%lld t=%lds\n",
                                 K - 2 - need, best, bestc, cliques, codes, xnodes, (long)(time(NULL) - t0));
    }
  }
}

static int ordv[32]; static int cap = 0;
static void gen(int depth, uint32_t used) {
  if (depth == W) {
    uint8_t tau[32]; for (int i = 0; i < W; i++) tau[ordv[i]] = ordv[(i + 1) % W];
    if (ncyc_ratio(tau, SIG) > 2) return;
    if (!memcmp(tau, SIG, W)) return;
    if (NP == cap) { cap = cap ? 2 * cap : 4096; PP = realloc(PP, (size_t)cap * W); }
    memcpy(PP + (size_t)NP * W, tau, W); NP++;
    return;
  }
  for (int v = 1; v < W; v++) if (!(used >> v & 1)) { ordv[depth] = v; gen(depth + 1, used | 1u << v); }
}

int main(int argc, char **argv) {
  W = atoi(argv[1]); K = atoi(argv[2]);
  if (argc > 3) maxprint = atoi(argv[3]);
  if (argc > 4) stage1only = atoi(argv[4]);
  int forceclique = argc > 5 ? atoi(argv[5]) : 0;
  if (argc > 6) DUMPF = fopen(argv[6], "w");
  t0 = time(NULL);
  for (int a = 0; a < W; a++) SIG[a] = (a + 1) % W;
  ordv[0] = 0; NP = 0; gen(1, 1);
  BW = (NP + 63) / 64;
  ADJ = calloc((size_t)NP * BW, sizeof(bw_t));
  long long edges = 0;
  for (int i = 0; i < NP; i++) for (int j = i + 1; j < NP; j++)
    if (ncyc_ratio(PP + (size_t)i * W, PP + (size_t)j * W) <= 2) {
      ADJ[(size_t)i * BW + j / 64] |= 1ULL << (j % 64); ADJ[(size_t)j * BW + i / 64] |= 1ULL << (i % 64); edges++;
    }
  fprintf(stderr, "w=%d k=%d perms adjacent to I and sigma: %d, edges %lld (density %.3f)\n", W, K, NP, edges,
          NP > 1 ? 2.0 * edges / ((double)NP * (NP - 1)) : 0.0);
  STK = calloc((size_t)BW * (K + 2), sizeof(bw_t));
  for (int i = 0; i < NP; i++) STK[i / 64] |= 1ULL << (i % 64);
  nmem = 0;
  if (W % 2 == 1 && K == W && !forceclique) {
    ncell = 0;
    for (int a = 0; a < W; a++) for (int b = 0; b < W; b++) {
      if (b == a || b == (a + 1) % W) { cellid[a][b] = -1; continue; }
      cellid[a][b] = ncell; CELL[ncell] = calloc(BW, sizeof(bw_t));
      for (int i = 0; i < NP; i++) if (PP[(size_t)i * W + a] == b) CELL[ncell][i / 64] |= 1ULL << (i % 64);
      ncell++;
    }
    uint64_t cov[16] = {0};
    fprintf(stderr, "exact-cover mode: %d cells\n", ncell);
    xcover(STK, cov, K - 2);
    fprintf(stderr, "xcover nodes %lld\n", xnodes);
  } else clique(STK, 0, K - 2);
  if (DUMPF) fclose(DUMPF);
  printf("TOTAL twostage w=%d k=%d perm-cliques=%lld cliques-with-code=%lld codes(labelled)=%lld time=%lds\n", W, K,
         cliques, cliques_with_code, codes, (long)(time(NULL) - t0));
  return 0;
}
