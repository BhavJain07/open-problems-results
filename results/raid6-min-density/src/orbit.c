// Orbit ansatz search: code = { I } U { phi^t X phi^-t : t = 0..m-1 },  X = tau + e_{r,c},
// phi = m-cycle (0 1 ... m-1) on the first m points (fixing m..w-1).  k = m + 1.
// By symmetry only X vs phi^t X phi^-t (t = 1..m/2) must be tested; X + I is automatic for a w-cycle tau
// (verified anyway by the independent checker).
// Enumerates all w-cycles tau (w <= 12 practical) unless 'rand' sampling is requested.
// Usage: orbit w m [maxprint] [samples seed]   (samples>0: random tau instead of exhaustive)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static int W, Mo, maxprint = 5;
static long long found = 0, tested = 0;
static int phi[32], phiinv[32];
static uint64_t rng = 88172645463325252ULL;
static uint64_t xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

static int crit(const int *tu, const int *tv, int ru, int cu, int rv, int cv) {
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

// conj by phi^t: tau' = phi^t tau phi^-t, i.e. tau'(phi^t(a)) = phi^t(tau(a))
static int PT[32][32]; // PT[t][a] = phi^t(a)
static void conj(const int *tau, int t, int *out) {
  for (int a = 0; a < W; a++) out[PT[t][a]] = PT[t][tau[a]];
}

static int tau[32];
static void test_tau(void) {
  // perm-level filter first: tau vs phi^t tau phi^-t must have <= 2 cycles for all t
  int ct[32][32];
  for (int t = 1; t < Mo; t++) {
    conj(tau, t, ct[t]);
    int inv[32], seen = 0, nc = 0;
    for (int a = 0; a < W; a++) inv[ct[t][a]] = a;
    uint32_t vis = 0;
    for (int a = 0; a < W; a++) if (!(vis >> a & 1)) {
      int x = a; do { vis |= 1u << x; x = inv[tau[x]]; } while (x != a);
      if (++nc > 2) break;
    }
    (void)seen;
    if (nc > 2) return;
  }
  for (int r = 0; r < W; r++) for (int c = 0; c < W; c++) {
    if (tau[r] == c) continue;
    tested++;
    int ok = 1;
    for (int t = 1; t <= Mo / 2 && ok; t++) {
      if (!crit(tau, ct[t], r, c, PT[t][r], PT[t][c])) ok = 0;
    }
    if (!ok) continue;
    found++;
    if (found <= maxprint) {
      printf("CODE w=%d k=%d :", W, Mo + 1);
      for (int t = 0; t < Mo; t++) {
        int tt[32]; if (t == 0) memcpy(tt, tau, sizeof(int) * W); else memcpy(tt, ct[t], sizeof(int) * W);
        printf(" [");
        for (int a = 0; a < W; a++) printf("%d%s", tt[a], a < W - 1 ? "," : "");
        printf(";%d,%d]", PT[t][r], PT[t][c]);
      }
      printf("\n"); fflush(stdout);
    }
  }
}

static int ord[32];
static void gen(int depth, uint32_t used) {
  if (depth == W) { for (int i = 0; i < W; i++) tau[ord[i]] = ord[(i + 1) % W]; test_tau(); return; }
  for (int v = 1; v < W; v++) if (!(used >> v & 1)) { ord[depth] = v; gen(depth + 1, used | 1u << v); }
}

int main(int argc, char **argv) {
  W = atoi(argv[1]); Mo = atoi(argv[2]);
  if (argc > 3) maxprint = atoi(argv[3]);
  long long samples = argc > 4 ? atoll(argv[4]) : 0;
  if (argc > 5) rng ^= (uint64_t)atoll(argv[5]) * 0x9E3779B97F4A7C15ULL;
  for (int a = 0; a < W; a++) phi[a] = a < Mo ? (a + 1) % Mo : a;
  for (int a = 0; a < W; a++) PT[0][a] = a;
  for (int t = 1; t < Mo; t++) for (int a = 0; a < W; a++) PT[t][a] = phi[PT[t - 1][a]];
  if (samples == 0) { ord[0] = 0; gen(1, 1); }
  else {
    for (long long s = 0; s < samples; s++) {
      int p[32]; for (int i = 0; i < W; i++) p[i] = i;
      for (int i = W - 1; i > 0; i--) { int j = xr() % (i + 1); int t = p[i]; p[i] = p[j]; p[j] = t; }
      for (int i = 0; i < W; i++) tau[p[i]] = p[(i + 1) % W];
      test_tau();
    }
  }
  printf("TOTAL orbit w=%d m=%d k=%d found=%lld bit-tested=%lld\n", W, Mo, Mo + 1, found, tested);
  return 0;
}
