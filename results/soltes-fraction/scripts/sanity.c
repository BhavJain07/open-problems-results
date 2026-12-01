// Sanity checks: C_11, Dobrynin's G(d,r) (K_{d,d} base, port cliques K_d, r hubs).
#include "graph.h"
static void report(Graph *g) {
  int *dist = malloc(sizeof(int)*g->n), *q = malloc(sizeof(int)*g->n);
  int64_t W = wiener(g, -1, dist, q); int cnt = 0;
  for (int v = 0; v < g->n; v++) { int64_t w = wiener(g, v, dist, q); if (w == W) cnt++; }
  printf("n=%d W=%lld soltes=%d\n", g->n, (long long)W, cnt);
  free(dist); free(q);
}
int main(void) {
  EdgeList e; el_init(&e, 11); for (int i = 0; i < 11; i++) el_add(&e, i, (i+1)%11);
  Graph g = g_build(&e); report(&g); g_free(&g); el_free(&e);
  int ds[2] = {2, 30}, rs[2] = {1, 26};
  for (int c = 0; c < 2; c++) {
    int d = ds[c], r = rs[c];
    // a_{ij}: index (i*d+j), b_{ij}: d*d + i*d+j, u_{it}: 2d^2 + i*r+t, v_{jt}: 2d^2+d*r + j*r+t
    int n = 2*d*(d+r); el_init(&e, n);
    for (int i = 0; i < d; i++) for (int j = 0; j < d; j++) {
      el_add(&e, i*d+j, d*d+i*d+j);
      for (int j2 = j+1; j2 < d; j2++) el_add(&e, i*d+j, i*d+j2);          // A_i clique
      for (int i2 = i+1; i2 < d; i2++) el_add(&e, d*d+i*d+j, d*d+i2*d+j);  // B_j clique
      for (int t = 0; t < r; t++) { el_add(&e, i*d+j, 2*d*d+i*r+t); el_add(&e, d*d+i*d+j, 2*d*d+d*r+j*r+t); }
    }
    g = g_build(&e);
    if (c == 0) report(&g);
    else {
      int *dist = malloc(sizeof(int)*n), *q = malloc(sizeof(int)*n);
      int64_t W = wiener(&g, -1, dist, q);
      printf("n=%d W=%lld dport=%lld dhub=%lld\n", n, (long long)W, (long long)(W - wiener(&g, 0, dist, q)), (long long)(W - wiener(&g, 2*d*d, dist, q)));
    }
    g_free(&g); el_free(&e);
  }
  return 0;
}
