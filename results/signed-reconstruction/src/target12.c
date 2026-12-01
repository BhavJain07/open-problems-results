/*
 * Targeted search (n <= 12) for non-reconstructible signed graphs on given underlying graphs.
 * Input (stdin): one graph per line: "n name a0 a1 ... a_{n-1}" (adjacency rows as decimal bitmasks).
 * For each graph G: compute Aut(G) (backtracking; skipped if > AUTCAP elements).
 * Switching classes on labelled G = F2^k (k = m - n + c, non-tree edges of a spanning forest).
 * A collision needs a class with nontrivial stabilizer (see WRITEUP), hence a class fixed by an
 * automorphism of prime order.  For every automorphism g of prime order (all of them), we compute
 * the fixed subspace of g on F2^k; if its dimension is <= MAXDIM we enumerate it completely,
 * otherwise we sample SAMPLE random fixed classes (and report the graph as "partial").
 * Each class is processed once per Aut-orbit: stabilizer H with cocycle, labels of all
 * s_A (A subset V) = min over H, decks, collisions (as in search.c).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#define TLIMIT 3.0 /* seconds of CPU per underlying graph */

#define MAXN 12
#define MAXM 66
#define AUTCAP 100000
#define WORKCAP 300000000LL /* max automorphism applications per graph */
#define MAXDIM 18
#define SAMPLE 20000
typedef unsigned __int128 u128;
typedef uint64_t u64;

static int n, m, adj[MAXN], eu[MAXM], ev[MAXM], eidx[MAXN][MAXN];
static u128 cut[1 << MAXN];
static int bfsorder[MAXN], par[MAXN], pe[MAXN], isroot[MAXN], k_nt, ntpos[MAXM];
static unsigned char (*auts)[MAXN]; static int naut, autcap, autover;
static int ap[MAXN], aused[MAXN];

static void aut_rec(int v) {
  if (autover) return;
  if (v == n) {
    if (naut >= AUTCAP) { autover = 1; return; }
    if (naut == autcap) { autcap *= 2; auts = realloc(auts, sizeof(*auts) * autcap); }
    for (int i = 0; i < n; i++) auts[naut][i] = ap[i];
    naut++; return;
  }
  for (int w = 0; w < n; w++) if (!aused[w]) {
    if (__builtin_popcount(adj[v]) != __builtin_popcount(adj[w])) continue;
    int ok = 1;
    for (int u = 0; u < v && ok; u++) if (((adj[v] >> u) & 1) != ((adj[w] >> ap[u]) & 1)) ok = 0;
    if (!ok) continue;
    aused[w] = 1; ap[v] = w; aut_rec(v + 1); aused[w] = 0;
  }
}
static inline u128 bit(int e) { return (u128)1 << e; }
static u128 norm(u128 mask, int *Sout) {
  int s[MAXN], S = 0;
  for (int i = 0; i < n; i++) {
    int v = bfsorder[i];
    s[v] = isroot[v] ? 0 : (s[par[v]] ^ (int)((mask >> pe[v]) & 1));
    if (s[v]) S |= 1 << v;
  }
  *Sout = S; return mask ^ cut[S];
}
static u64 gather(u128 mask) { u64 x = 0; for (int i = 0; i < k_nt; i++) x |= (u64)((mask >> ntpos[i]) & 1) << i; return x; }
static u128 scatter(u64 x) { u128 r = 0; for (int i = 0; i < k_nt; i++) if (x >> i & 1) r |= bit(ntpos[i]); return r; }
static u128 permute_edges(u128 mask, const unsigned char *g) {
  u128 r = 0;
  for (int e = 0; e < m; e++) if ((mask >> e) & 1) r |= bit(eidx[g[eu[e]]][g[ev[e]]]);
  return r;
}
static u64 act(const unsigned char *g, u64 x, int *S) { return gather(norm(permute_edges(scatter(x), g), S)); }

/* hash set of processed class indices */
static u64 *hs; static size_t hcap, hcnt;
static int hs_insert(u64 x) { /* returns 1 if newly inserted */
  if (hcnt * 2 >= hcap) {
    size_t oc = hcap; u64 *old = hs; hcap = hcap ? hcap * 2 : 1 << 16;
    hs = malloc(hcap * 8); memset(hs, 0xff, hcap * 8); hcnt = 0;
    for (size_t i = 0; i < oc; i++) if (old[i] != ~0ull) hs_insert(old[i]);
    free(old);
  }
  size_t h = (size_t)((x * 0x9E3779B97F4A7C15ull) >> 7) & (hcap - 1);
  while (hs[h] != ~0ull) { if (hs[h] == x) return 0; h = (h + 1) & (hcap - 1); }
  hs[h] = x; hcnt++; return 1;
}

static int order_of(const unsigned char *g) {
  int p[MAXN], o = 1;
  for (int i = 0; i < n; i++) p[i] = g[i];
  for (;;) { int id = 1; for (int i = 0; i < n; i++) if (p[i] != i) id = 0; if (id) return o;
    int q[MAXN]; for (int i = 0; i < n; i++) q[i] = g[p[i]]; memcpy(p, q, sizeof p); o++; }
}
static int isprime(int o) { if (o < 2) return 0; for (int d = 2; d * d <= o; d++) if (o % d == 0) return 0; return 1; }

static u128 label[1 << MAXN];
typedef struct { u128 d[MAXN]; u128 label; int A; } deckrec;
static int cmp128(const void *a, const void *b) { u128 x = *(const u128*)a, y = *(const u128*)b; return (x > y) - (x < y); }
static int cmpdeck(const void *a, const void *b) {
  const deckrec *x = a, *y = b;
  for (int i = 0; i < n; i++) if (x->d[i] != y->d[i]) return x->d[i] < y->d[i] ? -1 : 1;
  return (x->label > y->label) - (x->label < y->label);
}
static deckrec recs[1 << MAXN];
static int *hidx, *hS;
static long long classes_done, collisions;
static char gname[256];
static int comps_g; static long long work, filtered;
static u64 *cols; /* cols[a*64+i] = image of basis class i under automorphism a (linear) */
static inline u64 lin(int a, u64 x) { u64 y = 0; const u64 *c = cols + (size_t)a * 64; while (x) { y ^= c[__builtin_ctzll(x)]; x &= x - 1; } return y; }

static void process_class(u64 x) {
  /* mark orbit, compute stabilizer */
  int nh = 0;
  for (int a = 0; a < naut; a++) {
    u64 y = lin(a, x);
    hs_insert(y);
    if (y == x) { int S; u64 y2 = act(auts[a], x, &S); if (y2 != y) { fprintf(stderr, "BUG lin\n"); exit(1); } hidx[nh] = a; hS[nh] = S; nh++; }
  }
  classes_done++; work += naut;
  /* Tan, DPhil thesis (2023), Thm 5.17 (Stanley's argument): a non-reconstructible signed graph
     on n = 2m vertices has >= 2^(m-1) sets W with s_W isomorphic to s.  These W are among the
     <= |H| * 2^c sets C_h + (union of components), so classes with |H| 2^c < 2^(m-1) contain
     no non-reconstructible signed graph. */
  if (((long long)nh << comps_g) < (1LL << (n / 2 - 1))) { filtered++; return; } /* trivial stabilizer: reconstructible inside this class (see WRITEUP) unless disconnected; handled in exhaustive runs */
  u128 sigma = scatter(x);
  int N = 1 << n;
  for (int A = 0; A < N; A++) {
    u128 best = ~(u128)0;
    for (int h = 0; h < nh; h++) {
      const unsigned char *g = auts[hidx[h]]; int gA = 0;
      for (int v = 0; v < n; v++) if (A >> v & 1) gA |= 1 << g[v];
      u128 l = sigma ^ cut[hS[h] ^ gA];
      if (l < best) best = l;
    }
    label[A] = best;
  }
  int nr = 0;
  for (int A = 0; A < N; A++) {
    deckrec *r = &recs[nr++];
    for (int v = 0; v < n; v++) r->d[v] = label[A ^ (1 << v)];
    qsort(r->d, n, sizeof(u128), cmp128);
    r->label = label[A]; r->A = A;
  }
  qsort(recs, nr, sizeof(deckrec), cmpdeck);
  int u = 0;
  for (int i = 0; i < nr; i++) {
    if (u > 0 && recs[u - 1].label == recs[i].label) continue;
    recs[u++] = recs[i];
  }
  for (int i = 0; i < u;) {
    int j = i + 1;
    while (j < u && !memcmp(recs[j].d, recs[i].d, sizeof(u128) * n)) j++;
    if (j - i > 1) {
      collisions++;
      printf("COLLISION %s n=%d |Aut|=%d |H|=%d sigma=%016llx%016llx :", gname, n, naut, nh,
             (unsigned long long)(sigma >> 64), (unsigned long long)sigma);
      for (int t = i; t < j; t++) printf(" A=%d", recs[t].A);
      printf("\n"); fflush(stdout);
    }
    i = j;
  }
}

/* fixed subspace of linear map (columns col[i] = image of basis vector i) : kernel of M + I */
static int kernel_basis(u64 *col, int k, u64 *basis) {
  /* rows of (M+I)^T? we need x with sum_i x_i (col[i] ^ e_i) = 0. Gaussian elimination on vectors
     v_i = col[i]^e_i, tracking combinations. */
  u64 vec[64], comb[64]; int nb = 0;
  for (int i = 0; i < k; i++) { vec[i] = col[i] ^ (1ull << i); comb[i] = 1ull << i; }
  int used[64] = {0}; int rows = 0;
  u64 pv[64], pc[64]; int pb[64];
  for (int i = 0; i < k; i++) {
    u64 v = vec[i], c = comb[i];
    for (int r = 0; r < rows; r++) if (v >> pb[r] & 1) { v ^= pv[r]; c ^= pc[r]; }
    if (v) { int b = __builtin_ctzll(v); pv[rows] = v; pc[rows] = c; pb[rows] = b; rows++; }
    else basis[nb++] = c;
  }
  (void)used;
  return nb;
}

static u64 rng = 88172645463325252ull;
static u64 xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

int main(void) {
  autcap = 1024; auts = malloc(sizeof(*auts) * autcap);
  hidx = malloc(sizeof(int) * AUTCAP); hS = malloc(sizeof(int) * AUTCAP);
  char line[4096];
  while (fgets(line, sizeof line, stdin)) {
    char *p = line; int off;
    if (sscanf(p, "%d %255s%n", &n, gname, &off) != 2) continue;
    p += off;
    for (int i = 0; i < n; i++) { sscanf(p, "%d%n", &adj[i], &off); p += off; }
    m = 0;
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++)
      if (adj[i] >> j & 1) { eu[m] = i; ev[m] = j; eidx[i][j] = eidx[j][i] = m; m++; }
    for (int A = 0; A < (1 << n); A++) {
      u128 c = 0;
      for (int e = 0; e < m; e++) if (((A >> eu[e]) ^ (A >> ev[e])) & 1) c |= bit(e);
      cut[A] = c;
    }
    int seen[MAXN] = {0}, istree[MAXM] = {0}, q = 0, comps = 0;
    for (int r = 0; r < n; r++) if (!seen[r]) {
      comps++; seen[r] = 1; isroot[r] = 1; bfsorder[q++] = r;
      for (int h = q - 1; h < q; h++) { int v = bfsorder[h];
        for (int w = 0; w < n; w++) if ((adj[v] >> w & 1) && !seen[w]) {
          seen[w] = 1; isroot[w] = 0; par[w] = v; pe[w] = eidx[v][w]; istree[pe[w]] = 1; bfsorder[q++] = w; } }
    }
    k_nt = 0;
    for (int e = 0; e < m; e++) if (!istree[e]) ntpos[k_nt++] = e;
    naut = 0; autover = 0; memset(aused, 0, sizeof aused); aut_rec(0);
    if (autover) { printf("SKIP %s |Aut|>%d\n", gname, AUTCAP); fflush(stdout); continue; }
    if (k_nt > 63) { printf("SKIP %s k=%d\n", gname, k_nt); continue; }
    free(hs); hs = NULL; hcap = hcnt = 0;
    free(cols); cols = malloc((size_t)naut * 64 * 8);
    for (int a = 0; a < naut; a++) for (int i = 0; i < k_nt; i++) { int S; cols[(size_t)a * 64 + i] = act(auts[a], 1ull << i, &S); }
    classes_done = 0; work = 0; filtered = 0; comps_g = comps; long long coll0 = collisions; int partial = 0, maxdim = 0;
    /* identity class (sigma all positive) is fixed by everything: always processed */
    clock_t t0 = clock(); int timedout = 0;
    /* random order of automorphisms, so that a time-limited run samples them evenly */
    int *ord = malloc(sizeof(int) * naut);
    for (int a = 0; a < naut; a++) ord[a] = a;
    for (int a = naut - 1; a > 0; a--) { int b = (int)(xr() % (u64)(a + 1)); int t = ord[a]; ord[a] = ord[b]; ord[b] = t; }
    for (int ai = 0; ai < naut && !timedout; ai++) {
      int a = ord[ai];
      if ((double)(clock() - t0) / CLOCKS_PER_SEC > TLIMIT) { timedout = 1; partial = 1; break; }
      int o = order_of(auts[a]);
      if (!isprime(o)) continue;
      u64 col[64], basis[64]; int S;
      (void)S; for (int i = 0; i < k_nt; i++) col[i] = cols[(size_t)a * 64 + i];
      int d = kernel_basis(col, k_nt, basis);
      if (d > maxdim) maxdim = d;
      if (d <= MAXDIM) {
        /* Gray-code enumeration of the fixed subspace */
        u64 x = 0;
        for (u64 t = 0; t < (1ull << d); t++) {
          if (t) x ^= basis[__builtin_ctzll(t)];
          if (work > WORKCAP) { partial = 1; break; }
          if ((t & 4095) == 0 && (double)(clock() - t0) / CLOCKS_PER_SEC > TLIMIT) { timedout = 1; partial = 1; break; }
          if (hs_insert(x)) process_class(x);
        }
      } else {
        partial = 1;
        for (int t = 0; t < SAMPLE; t++) {
          u64 x = 0; for (int i = 0; i < d; i++) if (xr() & 1) x ^= basis[i];
          if (work > WORKCAP) break;
          if ((t & 1023) == 0 && (double)(clock() - t0) / CLOCKS_PER_SEC > TLIMIT) { timedout = 1; break; }
          if (hs_insert(x)) process_class(x);
        }
      }
    }
    free(ord);
    printf("GRAPH %s n=%d m=%d k=%d comps=%d |Aut|=%d classes_processed=%lld filtered=%lld maxfixdim=%d %s collisions=%lld\n",
           gname, n, m, k_nt, comps, naut, classes_done, filtered, maxdim, partial ? (timedout ? "PARTIAL(time)" : "PARTIAL") : "COMPLETE", collisions - coll0);
    fflush(stdout);
  }
  return 0;
}
