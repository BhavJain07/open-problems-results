// Generic evaluator. stdin: n m, then m edges (0-based), then q, then q query vertices (q=-1: all).
// stdout: W, then for each query v: "v W(G-v) Delta" (Delta = W(G)-W(G-v); 'disc' if G-v disconnected).
#include "graph.h"
int main(void) {
  int n, m; if (scanf("%d %d", &n, &m) != 2) return 1;
  EdgeList e; el_init(&e, n);
  for (int i = 0; i < m; i++) { int a, b; if (scanf("%d %d", &a, &b) != 2) return 1; el_add(&e, a, b); }
  Graph g = g_build(&e);
  int q; if (scanf("%d", &q) != 1) q = -1;
  int *dist = malloc(sizeof(int)*n), *queue = malloc(sizeof(int)*n);
  int64_t W = wiener(&g, -1, dist, queue);
  printf("W %lld\n", (long long)W);
  int cnt = q < 0 ? n : q;
  for (int k = 0; k < cnt; k++) {
    int v; if (q < 0) v = k; else if (scanf("%d", &v) != 1) break;
    int64_t w = wiener(&g, v, dist, queue);
    if (w < 0) printf("%d disc\n", v); else printf("%d %lld %lld\n", v, (long long)w, (long long)(W - w));
    fflush(stdout);
  }
  return 0;
}
