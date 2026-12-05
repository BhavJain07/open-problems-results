/* Tabu search for an induced subgraph on n vertices with minimum degree >= k.
   usage: indsub_ls graph.txt n k seconds seed [out]
   graph.txt: "N M" then M lines "i j".  Since the host graph is C4-free (polarity graph),
   any induced subgraph is C4-free; the output is re-verified by verify51.py anyway. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#define MAXN 400
int N, M, adjn[MAXN], adj[MAXN][MAXN], A[MAXN][MAXN];
int inS[MAXN], kd[MAXN], tabu[MAXN];
static unsigned long long rs;
static unsigned rnd(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)(rs >> 11); }
int n, k;
static int def(int d){ return d < k ? k - d : 0; }
int cost(void){ int c = 0; for (int v = 0; v < N; v++) if (inS[v]) c += def(kd[v]); return c; }
/* delta of swapping u (in S) out and w (not in S) in */
int delta(int u, int w){
  int d = -def(kd[u]);
  for (int i = 0; i < adjn[u]; i++){ int x = adj[u][i]; if (inS[x]) d += def(kd[x] - 1) - def(kd[x]); }
  int kw = kd[w] - A[u][w];
  d += def(kw);
  for (int i = 0; i < adjn[w]; i++){ int x = adj[w][i]; if (inS[x] && x != u){ int kx = kd[x] - A[u][x]; d += def(kx + 1) - def(kx); } }
  return d;
}
void apply(int u, int w){
  inS[u] = 0; for (int i = 0; i < adjn[u]; i++) kd[adj[u][i]]--;
  inS[w] = 1; for (int i = 0; i < adjn[w]; i++) kd[adj[w][i]]++;
}
int main(int argc, char **argv){
  if (argc < 6){ fprintf(stderr, "usage\n"); return 2; }
  FILE *f = fopen(argv[1], "r"); if (fscanf(f, "%d %d", &N, &M) != 2) return 2;
  for (int e = 0; e < M; e++){ int i, j; if (fscanf(f, "%d %d", &i, &j) != 2) return 2; adj[i][adjn[i]++] = j; adj[j][adjn[j]++] = i; A[i][j] = A[j][i] = 1; }
  fclose(f);
  n = atoi(argv[2]); k = atoi(argv[3]); double secs = atof(argv[4]); rs = 88172645463325252ULL ^ (unsigned long long)atoi(argv[5]) * 2654435761ULL;
  clock_t t0 = clock(); long it = 0; int best = 1 << 30, restarts = 0;
  while ((double)(clock() - t0) / CLOCKS_PER_SEC < secs){
    memset(inS, 0, sizeof inS); memset(kd, 0, sizeof kd); memset(tabu, 0, sizeof tabu);
    int cnt = 0; while (cnt < n){ int v = rnd() % N; if (!inS[v]){ inS[v] = 1; cnt++; } }
    for (int v = 0; v < N; v++) if (inS[v]) for (int i = 0; i < adjn[v]; i++) kd[adj[v][i]]++;
    int c = cost(); restarts++;
    for (long step = 0; step < 200000 && c > 0; step++, it++){
      int bd = 1 << 30, bu = -1, bw = -1, ties = 0;
      for (int u = 0; u < N; u++) if (inS[u] && tabu[u] <= it)
        for (int w = 0; w < N; w++) if (!inS[w] && tabu[w] <= it){
          int d = delta(u, w);
          if (d < bd){ bd = d; bu = u; bw = w; ties = 1; }
          else if (d == bd && rnd() % (++ties) == 0){ bu = u; bw = w; }
        }
      if (bu < 0) continue;
      apply(bu, bw); c += bd;
      tabu[bu] = it + 3 + rnd() % 7; tabu[bw] = it + 2 + rnd() % 5;
      if (c < best){ best = c;
        if (argc > 6){ char fn[512]; snprintf(fn, sizeof fn, "%s.best", argv[6]); FILE *o = fopen(fn, "w"); int idx[MAXN], m = 0, ne = 0;
          for (int v = 0; v < N; v++) idx[v] = inS[v] ? m++ : -1;
          for (int v = 0; v < N; v++) if (inS[v]) for (int i = 0; i < adjn[v]; i++){ int x = adj[v][i]; if (inS[x] && x > v) ne++; }
          fprintf(o, "%d %d\n", m, ne);
          for (int v = 0; v < N; v++) if (inS[v]) for (int i = 0; i < adjn[v]; i++){ int x = adj[v][i]; if (inS[x] && x > v) fprintf(o, "%d %d\n", idx[v], idx[x]); }
          fclose(o); } }
    }
    if (c == 0){
      printf("FOUND n=%d k=%d after %ld steps, %d restarts\n", n, k, it, restarts);
      if (argc > 6){ FILE *o = fopen(argv[6], "w"); int idx[MAXN], m = 0, ne = 0;
        for (int v = 0; v < N; v++) idx[v] = inS[v] ? m++ : -1;
        for (int v = 0; v < N; v++) if (inS[v]) for (int i = 0; i < adjn[v]; i++){ int x = adj[v][i]; if (inS[x] && x > v) ne++; }
        fprintf(o, "%d %d\n", m, ne);
        for (int v = 0; v < N; v++) if (inS[v]) for (int i = 0; i < adjn[v]; i++){ int x = adj[v][i]; if (inS[x] && x > v) fprintf(o, "%d %d\n", idx[v], idx[x]); }
        fclose(o); }
      return 0;
    }
  }
  printf("NOTFOUND n=%d k=%d best deficit %d, %ld steps, %d restarts\n", n, k, best, it, restarts);
  return 1;
}
