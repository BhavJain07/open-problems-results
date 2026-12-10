// Orbit-union ansatz: the code {I, X_2..X_k} is invariant under conjugation by a fixed permutation phi.
// Members = union of <phi>-orbits of candidates X = tau + e_{r,c} (tau a w-cycle).
// Step 1: all candidates (exhaustive over w-cycles, or random sample) whose orbit is internally compatible.
// Step 2: weighted clique search over orbits (edge = all cross pairs compatible) for total size k-1.
// Usage: orbits w k "cycle type, e.g. 4,4,1" [maxprint] [samples seed]
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static int W, K, Mo;
static int PT[64][32];
static uint64_t rng = 88172645463325252ULL;
static uint64_t xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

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

typedef struct { uint8_t t[32]; uint8_t r, c; } mat_t;
static int eqm(const mat_t *a, const mat_t *b) { return a->r == b->r && a->c == b->c && !memcmp(a->t, b->t, W); }
static int cmpm(const mat_t *a, const mat_t *b) { int x = memcmp(a->t, b->t, W); if (x) return x; if (a->r != b->r) return a->r - b->r; return a->c - b->c; }
static int compat(const mat_t *a, const mat_t *b) { return crit(a->t, b->t, a->r, a->c, b->r, b->c); }
static void conj(const mat_t *x, int t, mat_t *o) {
  for (int a = 0; a < W; a++) o->t[PT[t][a]] = PT[t][x->t[a]];
  o->r = PT[t][x->r]; o->c = PT[t][x->c];
}

typedef struct { mat_t m[64]; int s; uint32_t rows, cols; } orb_t;
static orb_t *O; static int nO = 0, capO = 0;
static long long nraw = 0;

static void consider(const uint8_t *tau) {
  mat_t x; memcpy(x.t, tau, W);
  for (int r = 0; r < W; r++) for (int c = 0; c < W; c++) {
    if (tau[r] == c) continue;
    x.r = r; x.c = c;
    mat_t orb[64]; int s = 0; int canon = 1;
    orb[0] = x; s = 1;
    for (int t = 1; t < Mo; t++) {
      mat_t y; conj(&x, t, &y);
      if (eqm(&y, &x)) break;
      if (cmpm(&y, &x) < 0) { canon = 0; break; }
      orb[s++] = y;
    }
    if (!canon) continue;
    if ((s + 0) > K - 1) continue;
    int ok = 1; uint32_t rows = 0, cols = 0;
    for (int i = 0; i < s && ok; i++) {
      if (rows >> orb[i].r & 1 || cols >> orb[i].c & 1) ok = 0;
      rows |= 1u << orb[i].r; cols |= 1u << orb[i].c;
    }
    for (int i = 1; i < s && ok; i++) if (!compat(&orb[0], &orb[i])) ok = 0;
    if (!ok) continue;
    nraw++;
    if (nO == capO) { capO = capO ? 2 * capO : 1024; O = realloc(O, sizeof(orb_t) * capO); }
    memcpy(O[nO].m, orb, sizeof(mat_t) * s); O[nO].s = s; O[nO].rows = rows; O[nO].cols = cols; nO++;
  }
}

static int ordv[32];
static void gen(int depth, uint32_t used) {
  if (depth == W) { uint8_t tau[32]; for (int i = 0; i < W; i++) tau[ordv[i]] = ordv[(i + 1) % W]; consider(tau); return; }
  for (int v = 1; v < W; v++) if (!(used >> v & 1)) { ordv[depth] = v; gen(depth + 1, used | 1u << v); }
}

static int orbcompat(int a, int b) {
  if (O[a].rows & O[b].rows || O[a].cols & O[b].cols) return 0;
  for (int j = 0; j < O[b].s; j++) if (!compat(&O[a].m[0], &O[b].m[j])) return 0;
  // by phi-invariance, rep of a vs all of b suffices only if orbit sizes divide nicely; check fully to be safe
  for (int i = 1; i < O[a].s; i++) for (int j = 0; j < O[b].s; j++) if (!compat(&O[a].m[i], &O[b].m[j])) return 0;
  return 1;
}

static long long found = 0; static int maxprint = 5;
static int chosen[40];
static void print_sol(int n) {
  printf("CODE w=%d k=%d :", W, K);
  for (int i = 0; i < n; i++) for (int j = 0; j < O[chosen[i]].s; j++) {
    const mat_t *m = &O[chosen[i]].m[j];
    printf(" [");
    for (int a = 0; a < W; a++) printf("%d%s", m->t[a], a < W - 1 ? "," : "");
    printf(";%d,%d]", m->r, m->c);
  }
  printf("\n"); fflush(stdout);
}
static void search(int *L, int n, int depth, int need) {
  if (need == 0) { found++; if (found <= maxprint) print_sol(depth); return; }
  int *L2 = malloc(sizeof(int) * (n + 1));
  for (int i = 0; i < n; i++) {
    int v = L[i];
    if (O[v].s > need) continue;
    int m = 0;
    for (int j = i + 1; j < n; j++) if (O[L[j]].s <= need - O[v].s && orbcompat(v, L[j])) L2[m++] = L[j];
    chosen[depth] = v;
    search(L2, m, depth + 1, need - O[v].s);
    if (found >= maxprint && maxprint > 0 && depth == 0 && found > 1000000) break;
  }
  free(L2);
}

int main(int argc, char **argv) {
  W = atoi(argv[1]); K = atoi(argv[2]);
  int phi[32], p = 0; char *s = argv[3];
  int types[32], nt = 0;
  while (*s) { types[nt++] = strtol(s, &s, 10); if (*s == ',') s++; }
  for (int i = 0; i < nt; i++) { for (int j = 0; j < types[i]; j++) phi[p + j] = p + (j + 1) % types[i]; p += types[i]; }
  if (p != W) { fprintf(stderr, "cycle type must sum to w\n"); return 1; }
  if (argc > 4) maxprint = atoi(argv[4]);
  long long samples = argc > 5 ? atoll(argv[5]) : 0;
  if (argc > 6) rng ^= (uint64_t)atoll(argv[6]) * 0x9E3779B97F4A7C15ULL;
  // order of phi
  Mo = 1; for (int i = 0; i < nt; i++) { int a = Mo, b = types[i]; while (b) { int t = a % b; a = b; b = t; } Mo = Mo / a * types[i]; }
  if (Mo > 64) { fprintf(stderr, "order too big\n"); return 1; }
  for (int a = 0; a < W; a++) PT[0][a] = a;
  for (int t = 1; t < Mo; t++) for (int a = 0; a < W; a++) PT[t][a] = phi[PT[t - 1][a]];
  if (samples == 0) { ordv[0] = 0; gen(1, 1); }
  else for (long long q = 0; q < samples; q++) {
    int pp[32]; for (int i = 0; i < W; i++) pp[i] = i;
    for (int i = W - 1; i > 0; i--) { int j = xr() % (i + 1); int t = pp[i]; pp[i] = pp[j]; pp[j] = t; }
    uint8_t tau[32]; for (int i = 0; i < W; i++) tau[pp[i]] = pp[(i + 1) % W];
    consider(tau);
  }
  fprintf(stderr, "w=%d k=%d phi-type=%s order=%d self-compatible orbits=%d\n", W, K, argv[3], Mo, nO);
  int *L = malloc(sizeof(int) * (nO + 1)); for (int i = 0; i < nO; i++) L[i] = i;
  search(L, nO, 0, K - 1);
  printf("TOTAL orbits w=%d k=%d type=%s orbits=%d found=%lld%s\n", W, K, argv[3], nO, found, samples ? " (sampled)" : "");
  return 0;
}
