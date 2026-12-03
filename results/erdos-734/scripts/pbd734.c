/* pbd734.c -- checker + experiments for Erdos #734.
 *
 * Modes:
 *   pbd734 check FILE      FILE: first line "n m", then m lines "k p1 .. pk" (0-based points).
 *                          Verifies every pair of [n] lies in exactly one block, all blocks have
 *                          size >= 2 and < n, and prints the block-size profile and
 *                          max multiplicity / sqrt(n).
 *   pbd734 planes QMAX SEED   For every prime power q <= QMAX builds PG(2,q), verifies it is a PBD,
 *                          then for a battery of point subsets S verifies the induced design is a
 *                          PBD, checks the exact identities  sum x_L = n(q+1),
 *                          sum x_L(x_L-1) = n(n-1), the variance bound Var <= mu (Lemma 1), and
 *                          the Chebyshev lower bound on the max multiplicity (Lemma 1 corollary).
 * Build: cc -O2 -o pbd734 pbd734.c -lm
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

/* ---------- generic PBD verification ---------- */
typedef struct { int n, m; int *off; int *pts; } Design; /* block b = pts[off[b]..off[b+1]) */

static int verify_pbd(const Design *D, int require_nontrivial, char *err, size_t errlen) {
  int n = D->n;
  uint8_t *cov = calloc((size_t)n * n, 1);
  if (!cov) { snprintf(err, errlen, "oom"); return 0; }
  for (int b = 0; b < D->m; b++) {
    int k = D->off[b + 1] - D->off[b];
    if (k < 2) { snprintf(err, errlen, "block %d has size %d", b, k); free(cov); return 0; }
    if (require_nontrivial && k >= n) { snprintf(err, errlen, "trivial block"); free(cov); return 0; }
    const int *p = D->pts + D->off[b];
    for (int i = 0; i < k; i++) for (int j = i + 1; j < k; j++) {
      int a = p[i], c = p[j];
      if (a < 0 || a >= n || c < 0 || c >= n || a == c) { snprintf(err, errlen, "bad point in block %d", b); free(cov); return 0; }
      if (a > c) { int t = a; a = c; c = t; }
      if (cov[(size_t)a * n + c]++) { snprintf(err, errlen, "pair {%d,%d} covered twice", a, c); free(cov); return 0; }
    }
  }
  for (int a = 0; a < n; a++) for (int c = a + 1; c < n; c++)
    if (!cov[(size_t)a * n + c]) { snprintf(err, errlen, "pair {%d,%d} uncovered", a, c); free(cov); return 0; }
  free(cov);
  return 1;
}

static int profile_max(const Design *D, int *argmax) {
  int *cnt = calloc(D->n + 2, sizeof(int)); int best = 0, bt = 0;
  for (int b = 0; b < D->m; b++) { int k = D->off[b + 1] - D->off[b]; if (++cnt[k] > best) { best = cnt[k]; bt = k; } }
  free(cnt); if (argmax) *argmax = bt; return best;
}

/* ---------- GF(q) ---------- */
static int Q, P, E; static int *ADD, *MUL; /* tables q x q */
static int is_prime(int x) { if (x < 2) return 0; for (int d = 2; d * d <= x; d++) if (x % d == 0) return 0; return 1; }
static int prime_power(int q, int *p, int *e) {
  for (int d = 2; d <= q; d++) if (q % d == 0) { if (!is_prime(d)) return 0; int t = q, k = 0; while (t % d == 0) { t /= d; k++; } if (t != 1) return 0; *p = d; *e = k; return 1; }
  return 0;
}
/* elements: integers 0..q-1 = coefficient vectors base p (deg < e) */
static void poly_mul_mod(const int *a, const int *b, const int *mod, int *r) { /* mod monic deg e, mod[0..e] */
  int t[64] = {0};
  for (int i = 0; i < E; i++) for (int j = 0; j < E; j++) t[i + j] = (t[i + j] + a[i] * b[j]) % P;
  for (int d = 2 * E - 2; d >= E; d--) { int c = t[d]; if (!c) continue; for (int i = 0; i <= E; i++) t[d - E + i] = ((t[d - E + i] - c * mod[i]) % P + P) % P; }
  for (int i = 0; i < E; i++) r[i] = t[i];
}
static void to_vec(int x, int *v) { for (int i = 0; i < E; i++) { v[i] = x % P; x /= P; } }
static int from_vec(const int *v) { int x = 0; for (int i = E - 1; i >= 0; i--) x = x * P + v[i]; return x; }
static int setup_field(int q) {
  if (!prime_power(q, &P, &E)) return 0;
  Q = q; free(ADD); free(MUL); ADD = malloc(sizeof(int) * q * q); MUL = malloc(sizeof(int) * q * q);
  int mod[64];
  /* find monic irreducible of degree E: check no root-free factorization by testing that x generates a field:
     simplest: brute force candidate, build mult table, test every nonzero has an inverse. */
  int ncand = 1; for (int i = 0; i < E; i++) ncand *= P;
  for (int c = 0; c < ncand; c++) {
    int t = c; for (int i = 0; i < E; i++) { mod[i] = t % P; t /= P; } mod[E] = 1;
    if (E > 1 && mod[0] == 0) continue;
    int va[64], vb[64], vr[64];
    for (int a = 0; a < q; a++) for (int b = 0; b < q; b++) {
      to_vec(a, va); to_vec(b, vb);
      for (int i = 0; i < E; i++) vr[i] = (va[i] + vb[i]) % P; ADD[a * q + b] = from_vec(vr);
      poly_mul_mod(va, vb, mod, vr); MUL[a * q + b] = from_vec(vr);
    }
    int ok = 1;
    for (int a = 1; a < q && ok; a++) { int inv = 0; for (int b = 1; b < q; b++) if (MUL[a * q + b] == 1) { inv = 1; break; } if (!inv) ok = 0; }
    if (ok) return 1;
  }
  return 0;
}

/* ---------- PG(2,q) ---------- */
typedef struct { int N; int (*pt)[3]; int *line_pts; /* N x (q+1) */ } Plane;
static int normidx(int x, int y, int z) { /* index of normalized point */
  if (z) return x * Q + y; if (y) return Q * Q + x; return Q * Q + Q; }
static void build_plane(Plane *pl) {
  int q = Q, N = q * q + q + 1; pl->N = N; pl->pt = malloc(sizeof(int[3]) * N);
  for (int x = 0; x < q; x++) for (int y = 0; y < q; y++) { int i = normidx(x, y, 1); pl->pt[i][0] = x; pl->pt[i][1] = y; pl->pt[i][2] = 1; }
  for (int x = 0; x < q; x++) { int i = normidx(x, 1, 0); pl->pt[i][0] = x; pl->pt[i][1] = 1; pl->pt[i][2] = 0; }
  pl->pt[N - 1][0] = 1; pl->pt[N - 1][1] = 0; pl->pt[N - 1][2] = 0;
  pl->line_pts = malloc(sizeof(int) * N * (q + 1));
  for (int L = 0; L < N; L++) { int c = 0; const int *a = pl->pt[L];
    for (int i = 0; i < N; i++) { const int *b = pl->pt[i];
      int s = ADD[MUL[a[0] * q + b[0]] * q + MUL[a[1] * q + b[1]]]; s = ADD[s * q + MUL[a[2] * q + b[2]]];
      if (s == 0) { if (c > q) { fprintf(stderr, "line too big\n"); exit(1); } pl->line_pts[L * (q + 1) + c++] = i; } }
    if (c != q + 1) { fprintf(stderr, "line size %d != q+1\n", c); exit(1); } }
}
/* induced design on S (mask), points relabelled 0..n-1 */
static void induced(const Plane *pl, const uint8_t *in, Design *D, int *n_out) {
  int q = Q, N = pl->N; int *lab = malloc(sizeof(int) * N), n = 0;
  for (int i = 0; i < N; i++) lab[i] = in[i] ? n++ : -1;
  D->n = n; D->m = 0; D->off = malloc(sizeof(int) * (N + 1)); D->pts = malloc(sizeof(int) * N * (q + 1)); D->off[0] = 0;
  for (int L = 0; L < N; L++) { int c = 0, base = D->off[D->m];
    for (int j = 0; j <= q; j++) { int p = pl->line_pts[L * (q + 1) + j]; if (in[p]) D->pts[base + c++] = lab[p]; }
    if (c >= 2) { D->m++; D->off[D->m] = base + c; } }
  free(lab); *n_out = n;
}

static uint64_t rng = 88172645463325252ULL;
static uint64_t xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

static void report_subset(const Plane *pl, const uint8_t *in, const char *name) {
  int q = Q, N = pl->N; Design D; int n;
  induced(pl, in, &D, &n);
  char err[128]; int ok = verify_pbd(&D, 0, err, sizeof err);
  /* identities over ALL N lines (including 0/1-point lines) */
  long double s1 = 0, s2 = 0;
  for (int L = 0; L < N; L++) { int x = 0; for (int j = 0; j <= q; j++) x += in[pl->line_pts[L * (q + 1) + j]]; s1 += x; s2 += (long double)x * (x - 1); }
  int id1 = (s1 == (long double)n * (q + 1)), id2 = (s2 == (long double)n * (n - 1));
  long double mu = s1 / N, var = (s2 + s1) / N - mu * mu;
  int var_ok = var <= mu + 1e-9;
  int tmax; int mx = profile_max(&D, &tmax);
  /* Chebyshev: >= 3N/4 lines lie within 2 sqrt(mu) of mu; if mu-2sqrt(mu) >= 2 these are blocks */
  long double lb = -1; if (mu - 2 * sqrtl(mu) >= 2) lb = (0.75L * N) / (4 * sqrtl(mu) + 1);
  printf("q=%3d %-22s n=%6d blocks=%7d PBD=%s id=%d%d Var=%.3Lf mu=%.3Lf VarLEmu=%d maxmult=%6d (size %3d) max/sqrt(n)=%7.2f",
         q, name, n, D.m, ok ? "ok" : err, id1, id2, var, mu, var_ok, mx, tmax, mx / sqrt((double)n));
  if (lb > 0) printf(" LB=%.1Lf LBok=%d", lb, (long double)mx >= lb); printf("\n");
  free(D.off); free(D.pts);
}

int main(int argc, char **argv) {
  if (argc >= 3 && !strcmp(argv[1], "check")) {
    FILE *f = fopen(argv[2], "r"); if (!f) { perror("open"); return 1; }
    Design D; if (fscanf(f, "%d %d", &D.n, &D.m) != 2) return 1;
    D.off = malloc(sizeof(int) * (D.m + 1)); D.off[0] = 0; int cap = 1 << 20; D.pts = malloc(sizeof(int) * cap);
    for (int b = 0; b < D.m; b++) { int k; if (fscanf(f, "%d", &k) != 1) return 1;
      if (D.off[b] + k > cap) { cap = 2 * (D.off[b] + k); D.pts = realloc(D.pts, sizeof(int) * cap); }
      for (int i = 0; i < k; i++) if (fscanf(f, "%d", &D.pts[D.off[b] + i]) != 1) return 1; D.off[b + 1] = D.off[b] + k; }
    char err[128]; int ok = verify_pbd(&D, 1, err, sizeof err); int t; int mx = profile_max(&D, &t);
    printf("n=%d m=%d PBD=%s maxmult=%d (size %d) max/sqrt(n)=%.3f\n", D.n, D.m, ok ? "ok" : err, mx, t, mx / sqrt((double)D.n));
    return ok ? 0 : 2;
  }
  if (argc >= 3 && !strcmp(argv[1], "planes")) {
    int qmax = atoi(argv[2]); if (argc >= 4) rng ^= strtoull(argv[3], 0, 10) * 0x9E3779B97F4A7C15ULL;
    for (int q = 2; q <= qmax; q++) {
      int p, e; if (!prime_power(q, &p, &e)) continue;
      if (!setup_field(q)) { printf("q=%d field FAIL\n", q); return 1; }
      Plane pl; build_plane(&pl); int N = pl.N;
      uint8_t *in = malloc(N);
      memset(in, 1, N); report_subset(&pl, in, "full-plane");
      double dens[3] = {0.25, 0.5, 0.75}; const char *dn[3] = {"random-0.25", "random-0.50", "random-0.75"};
      for (int d = 0; d < 3; d++) { for (int i = 0; i < N; i++) in[i] = (xr() % 1000000) < dens[d] * 1000000; report_subset(&pl, in, dn[d]); }
      /* affine plane minus a 'staircase': keep (x,y,1) with y-index < x-index (triangle) */
      memset(in, 0, N); for (int x = 0; x < q; x++) for (int y = 0; y < q; y++) if (y < x) in[normidx(x, y, 1)] = 1; report_subset(&pl, in, "triangle");
      /* complement of union of ~q/2 random lines */
      memset(in, 1, N); for (int t = 0; t < q / 2 + 1; t++) { int L = xr() % N; for (int j = 0; j <= q; j++) in[pl.line_pts[L * (q + 1) + j]] = 0; } report_subset(&pl, in, "minus-q/2-lines");
      /* graded density: keep affine point (x,y) with prob x/q -- deliberately skewed */
      memset(in, 0, N); for (int x = 0; x < q; x++) for (int y = 0; y < q; y++) in[normidx(x, y, 1)] = (xr() % q) < (unsigned)x; report_subset(&pl, in, "graded-random");
      free(in); free(pl.pt); free(pl.line_pts);
    }
    return 0;
  }
  fprintf(stderr, "usage: pbd734 check FILE | pbd734 planes QMAX [SEED]\n"); return 1;
}
