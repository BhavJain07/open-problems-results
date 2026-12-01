// Orbital lottery: G = G0 (+/-) union of chosen orbitals of a group A <= Aut(G0).
// A-orbits on vertices stay unions of Aut(G)-orbits, so W(G) = 1/2 sum size*T(rep) and
// Delta is constant on each A-orbit.
// stdin: n m, edges; R, then R lines "rep size"; K, then for each orbital: "type cnt a1 b1 a2 b2 ..."
//   (type 1 = non-edge orbital (may add), 0 = edge orbital (may remove)).
// args: maxk [mode] ; enumerates all subsets of size <= maxk of the K orbitals (toggle).
// Prints any subset where Soltes count*5 > 4n ("HIT"), and near misses on the largest orbit ("NEAR").
#include "graph.h"
static int n, m, R, K;
static int *eu, *ev, *rep, *rsz, *otype, *ocnt, **oa, **ob;
static unsigned char *A; // adjacency matrix
static int *dist, *queue;
static int nearthr = 50; static long maxedges = 1L<<40; static long curedges = 0;

static Graph build(void) {
  EdgeList e; el_init(&e, n);
  for (int i = 0; i < n; i++) for (int j = i+1; j < n; j++) if (A[(size_t)i*n+j]) el_add(&e, i, j);
  Graph g = g_build(&e); el_free(&e); return g;
}
static void toggle(int k) {
  for (int t = 0; t < ocnt[k]; t++) { int a = oa[k][t], b = ob[k][t]; curedges += A[(size_t)a*n+b] ? -1 : 1; A[(size_t)a*n+b] ^= 1; A[(size_t)b*n+a] ^= 1; }
}
static void evaluate(int *sel, int ks) {
  Graph g = build();
  int64_t W2 = 0;
  for (int r = 0; r < R; r++) { int64_t t = bfs_sum(&g, rep[r], -1, dist, queue); if (t < 0) { g_free(&g); return; } W2 += t * rsz[r]; }
  int64_t W = W2/2;
  int good = 0, bad = 0; long long d0 = 0;
  char buf[4096]; int len = 0;
  for (int r = 0; r < R; r++) {
    int64_t w = wiener(&g, rep[r], dist, queue);
    long long dl = w < 0 ? 999999999LL : (long long)(W - w);
    if (r == 0) d0 = dl;
    len += snprintf(buf+len, sizeof(buf)-len, " %d:%lld", rsz[r], dl);
    if (dl == 0) good += rsz[r]; else bad += rsz[r];
    if (5*bad >= n) break;  // cannot exceed 4/5 any more
  }
  if (5*good > 4*n || (d0 < nearthr && d0 > -nearthr)) {
    printf("%s good=%d n=%d W=%lld sel=", 5*good > 4*n ? "HIT" : "NEAR", good, n, (long long)W);
    for (int i = 0; i < ks; i++) printf("%d,", sel[i]);
    printf(" deltas%s\n", buf); fflush(stdout);
  }
  g_free(&g);
}
static long long cnt = 0;
static void rec(int start, int *sel, int ks, int maxk) {
  if (curedges <= maxedges) { evaluate(sel, ks); cnt++; }
  if (ks == maxk) return;
  for (int k = start; k < K; k++) { toggle(k); sel[ks] = k; rec(k+1, sel, ks+1, maxk); toggle(k); }
}
int main(int argc, char **argv) {
  int maxk = atoi(argv[1]); if (argc > 2) nearthr = atoi(argv[2]); if (argc > 3) maxedges = atol(argv[3]);
  if (scanf("%d %d", &n, &m) != 2) return 1;
  A = calloc((size_t)n*n, 1); curedges = m;
  for (int i = 0; i < m; i++) { int a, b; scanf("%d %d", &a, &b); A[(size_t)a*n+b] = A[(size_t)b*n+a] = 1; }
  scanf("%d", &R); rep = malloc(sizeof(int)*R); rsz = malloc(sizeof(int)*R);
  for (int r = 0; r < R; r++) scanf("%d %d", &rep[r], &rsz[r]);
  scanf("%d", &K); otype = malloc(sizeof(int)*K); ocnt = malloc(sizeof(int)*K); oa = malloc(sizeof(int*)*K); ob = malloc(sizeof(int*)*K);
  for (int k = 0; k < K; k++) { scanf("%d %d", &otype[k], &ocnt[k]); oa[k] = malloc(sizeof(int)*ocnt[k]); ob[k] = malloc(sizeof(int)*ocnt[k]);
    for (int t = 0; t < ocnt[k]; t++) scanf("%d %d", &oa[k][t], &ob[k][t]); }
  dist = malloc(sizeof(int)*n); queue = malloc(sizeof(int)*n);
  int sel[64];
  rec(0, sel, 0, maxk);
  fprintf(stderr, "evaluated %lld\n", cnt);
  return 0;
}
