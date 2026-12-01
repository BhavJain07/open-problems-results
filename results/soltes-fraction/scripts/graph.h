// Minimal graph utilities: CSR adjacency, BFS transmissions, Wiener index of G and G - v.
#ifndef GRAPH_H
#define GRAPH_H
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef struct {
  int n, m;          // m = number of undirected edges
  int *off, *adj;    // CSR
} Graph;

typedef struct { int n, cap, cnt; int *u, *v; } EdgeList;

static void el_init(EdgeList *e, int n) { e->n = n; e->cap = 1024; e->cnt = 0; e->u = malloc(sizeof(int)*e->cap); e->v = malloc(sizeof(int)*e->cap); }
static void el_add(EdgeList *e, int a, int b) {
  if (e->cnt == e->cap) { e->cap *= 2; e->u = realloc(e->u, sizeof(int)*e->cap); e->v = realloc(e->v, sizeof(int)*e->cap); }
  e->u[e->cnt] = a; e->v[e->cnt] = b; e->cnt++;
}
static void el_free(EdgeList *e) { free(e->u); free(e->v); }

// Build CSR, removing duplicate edges and loops.
static Graph g_build(EdgeList *e) {
  Graph g; g.n = e->n;
  int *deg = calloc(g.n, sizeof(int));
  for (int k = 0; k < e->cnt; k++) if (e->u[k] != e->v[k]) { deg[e->u[k]]++; deg[e->v[k]]++; }
  g.off = malloc(sizeof(int)*(g.n+1)); g.off[0] = 0;
  for (int i = 0; i < g.n; i++) g.off[i+1] = g.off[i] + deg[i];
  int *tmp = malloc(sizeof(int)*g.off[g.n]);
  int *pos = malloc(sizeof(int)*g.n); for (int i = 0; i < g.n; i++) pos[i] = g.off[i];
  for (int k = 0; k < e->cnt; k++) if (e->u[k] != e->v[k]) { tmp[pos[e->u[k]]++] = e->v[k]; tmp[pos[e->v[k]]++] = e->u[k]; }
  // dedupe per vertex
  int *mark = calloc(g.n, sizeof(int));
  g.adj = malloc(sizeof(int)*(g.off[g.n]+1));
  int w = 0; int *noff = malloc(sizeof(int)*(g.n+1)); noff[0] = 0;
  for (int i = 0; i < g.n; i++) {
    for (int k = g.off[i]; k < g.off[i+1]; k++) { int x = tmp[k]; if (mark[x] != i+1) { mark[x] = i+1; g.adj[w++] = x; } }
    noff[i+1] = w;
  }
  free(g.off); g.off = noff; g.m = w/2;
  free(tmp); free(pos); free(deg); free(mark);
  return g;
}
static void g_free(Graph *g) { free(g->off); free(g->adj); }

// BFS from s, skipping vertex skip (-1 for none). Returns sum of distances, or -1 if some vertex
// (other than skip) unreachable. dist/queue are scratch arrays of size n.
static int64_t bfs_sum(const Graph *g, int s, int skip, int *dist, int *queue) {
  for (int i = 0; i < g->n; i++) dist[i] = -1;
  if (skip >= 0) dist[skip] = -2;
  int h = 0, t = 0; queue[t++] = s; dist[s] = 0; int64_t sum = 0;
  while (h < t) {
    int x = queue[h++]; int dx = dist[x];
    for (int k = g->off[x]; k < g->off[x+1]; k++) { int y = g->adj[k]; if (dist[y] == -1) { dist[y] = dx+1; sum += dx+1; queue[t++] = y; } }
  }
  int expect = g->n - (skip >= 0 ? 1 : 0);
  return (t == expect) ? sum : -1;
}

// Wiener index of G - skip (skip=-1: G itself). Returns -1 if disconnected.
static int64_t wiener(const Graph *g, int skip, int *dist, int *queue) {
  int64_t tot = 0;
  for (int s = 0; s < g->n; s++) {
    if (s == skip) continue;
    int64_t t = bfs_sum(g, s, skip, dist, queue);
    if (t < 0) return -1;
    tot += t;
  }
  return tot/2;
}
#endif
