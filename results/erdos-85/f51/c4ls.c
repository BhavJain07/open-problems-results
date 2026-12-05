/* Edge local search for a C4-free graph on n <= 64 vertices with min degree >= k, max degree <= D.
   The current graph is always C4-free. Move: add an edge uv at a deficient vertex u
   (deg v < D) and delete the middle edge ab of every path u-a-b-v (this keeps the graph C4-free).
   Cost = sum over vertices of max(0, k - deg). Tabu on re-adding deleted edges; random restarts.
   usage: c4ls n k D seconds seed [out] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
typedef unsigned long long u64;
int n, k, D; u64 adj[64]; long tabu[64][64];
static u64 rs;
static unsigned rnd(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)(rs >> 11); }
static int deg(int v){ return __builtin_popcountll(adj[v]); }
static int def(int d){ return d < k ? k - d : 0; }
/* collect middle edges of paths u-a-b-v (a != v, b != u) */
static int conflicts(int u, int v, int *ea, int *eb){
  int m = 0; u64 Nu = adj[u] & ~(1ULL << v), Nv = adj[v] & ~(1ULL << u);
  for (u64 s = Nu; s; s &= s - 1){ int a = __builtin_ctzll(s); u64 t = adj[a] & Nv;
    for (; t; t &= t - 1){ int b = __builtin_ctzll(t); ea[m] = a; eb[m] = b; m++; } }
  return m;
}
static int cost(void){ int c = 0; for (int v = 0; v < n; v++) c += def(deg(v)); return c; }
static int c4free(void){
  for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (__builtin_popcountll(adj[i] & adj[j]) > 1) return 0;
  return 1;
}
int main(int argc, char **argv){
  n = atoi(argv[1]); k = atoi(argv[2]); D = atoi(argv[3]); double secs = atof(argv[4]);
  rs = 0x9E3779B97F4A7C15ULL ^ ((u64)atoi(argv[5]) * 0xBF58476D1CE4E5B9ULL);
  clock_t t0 = clock(); long it = 0; int best = 1 << 30, restarts = 0;
  int ea[512], eb[512];
  while ((double)(clock() - t0) / CLOCKS_PER_SEC < secs){
    memset(adj, 0, sizeof adj); memset(tabu, 0, sizeof tabu); restarts++;
    int c = cost(), lbest = c; long lastimp = 0;
    for (long step = 0; c > 0 && step - lastimp < 200000; step++, it++){
      /* candidate moves: u deficient, all v */
      int bd = 1 << 30, bu = -1, bv = -1, ties = 0;
      for (int u = 0; u < n; u++){ if (deg(u) >= k) continue;
        for (int v = 0; v < n; v++){ if (v == u || (adj[u] >> v & 1) || deg(v) >= D) continue;
          if (tabu[u][v] > it) continue;
          int m = conflicts(u, v, ea, eb);
          /* degree changes */
          int dd[64]; memset(dd, 0, sizeof dd); dd[u]++; dd[v]++;
          for (int i = 0; i < m; i++){ dd[ea[i]]--; dd[eb[i]]--; }
          int d = 0; for (int x = 0; x < n; x++) if (dd[x]) d += def(deg(x) + dd[x]) - def(deg(x));
          d = d * 4 + m; /* prefer fewer deletions on ties */
          if (d < bd){ bd = d; bu = u; bv = v; ties = 1; }
          else if (d == bd && rnd() % (++ties) == 0){ bu = u; bv = v; }
        } }
      if (bu < 0) break;
      if (rnd() % 50 == 0){ /* noise: random deficient u, random v */
        int tries = 0; do { bu = rnd() % n; bv = rnd() % n; tries++; } while ((bu == bv || deg(bu) >= k || (adj[bu] >> bv & 1) || deg(bv) >= D) && tries < 1000);
        if (tries >= 1000) continue;
      }
      int m = conflicts(bu, bv, ea, eb);
      for (int i = 0; i < m; i++){ int a = ea[i], b = eb[i];
        if (adj[a] >> b & 1){ adj[a] &= ~(1ULL << b); adj[b] &= ~(1ULL << a); tabu[a][b] = tabu[b][a] = it + 5 + rnd() % 20; } }
      adj[bu] |= 1ULL << bv; adj[bv] |= 1ULL << bu;
      c = cost();
      if (c < lbest){ lbest = c; lastimp = step; }
      if (c < best) best = c;
    }
    if (c == 0){
      if (!c4free()){ printf("BUG not C4-free\n"); return 3; }
      int ne = 0; for (int i = 0; i < n; i++) ne += deg(i); ne /= 2;
      int mx = 0; for (int i = 0; i < n; i++) if (deg(i) > mx) mx = deg(i);
      printf("FOUND n=%d k=%d edges=%d maxdeg=%d after %ld steps, %d restarts\n", n, k, ne, mx, it, restarts);
      if (argc > 6){ FILE *o = fopen(argv[6], "w"); fprintf(o, "%d %d\n", n, ne);
        for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (adj[i] >> j & 1) fprintf(o, "%d %d\n", i, j);
        fclose(o); }
      return 0;
    }
  }
  printf("NOTFOUND n=%d k=%d best deficit %d, %ld steps, %d restarts\n", n, k, best, it, restarts);
  return 1;
}
