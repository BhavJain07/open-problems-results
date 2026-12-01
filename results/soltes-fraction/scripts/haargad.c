// Hub gadgets on arc-transitive Haar graphs of Z_N: (g,0) ~ (g+s,1), s in S = c*<a> (|<a>| = d).
// Automorphisms: translations, x -> a x (cycles port index), flip (g,i) -> (-g,1-i).
// Gadget per vertex: d ports (index i <-> s = c a^i), r hubs (adjacent to all ports), port graph = circulant D.
// usage: haargad dmin dmax Nmin Nmax rmin rmax [onlyunitc]
#include "graph.h"
static long long powmod(long long a, long long e, long long m) { long long r = 1 % m; a %= m; while (e) { if (e&1) r = r*a%m; a = a*a%m; e >>= 1; } return r; }
static int gcd(int a, int b) { while (b) { int t = a%b; a = b; b = t; } return a; }
int main(int argc, char **argv) {
  int dmin = atoi(argv[1]), dmax = atoi(argv[2]), Nmin = atoi(argv[3]), Nmax = atoi(argv[4]), rmin = atoi(argv[5]), rmax = atoi(argv[6]);
  for (int N = Nmin; N <= Nmax; N++) for (int d = dmin; d <= dmax; d++) {
    // distinct subgroups of order d
    static int subs[2048][40]; int nsub = 0;
    for (int a = 2; a < N; a++) {
      if (gcd(a, N) != 1) continue;
      int ord = 0; long long x = 1; do { x = x*a%N; ord++; } while (x != 1 && ord <= d);
      if (ord != d) continue;
      int el[40]; for (int k = 0; k < d; k++) el[k] = (int)powmod(a, k, N);
      int so[40]; memcpy(so, el, sizeof(int)*d);
      for (int i = 0; i < d; i++) for (int j = i+1; j < d; j++) if (so[j] < so[i]) { int t = so[i]; so[i] = so[j]; so[j] = t; }
      int dup = 0; for (int q = 0; q < nsub; q++) if (!memcmp(subs[q]+1, so, sizeof(int)*d)) { dup = 1; break; }
      if (dup || nsub >= 2048) continue;
      subs[nsub][0] = a; memcpy(subs[nsub]+1, so, sizeof(int)*d); nsub++;
    }
    for (int q = 0; q < nsub; q++) {
      int a = subs[q][0];
      // cosets c*<a> with c ranging over divisors-type representatives: c | N (non-units) and c = 1
      for (int c = 1; c < N; c++) {
        if (N % c != 0 && c != 1) continue;
        if (c > 1 && gcd(c, N) == 1) continue;
        int S[40]; for (int k = 0; k < d; k++) S[k] = (int)((long long)c * powmod(a, k, N) % N);
        // distinct?
        int ok = 1; for (int i = 0; i < d; i++) for (int j = i+1; j < d; j++) if (S[i] == S[j]) ok = 0;
        if (!ok) continue;
        // connectivity: differences generate Z_N
        int g = N; for (int i = 1; i < d; i++) g = gcd(g, (S[i]-S[0]+N)%N); if (g != 1) continue;
        // girth info: count repeated differences
        int rep = 0; for (int i = 0; i < d; i++) for (int j = 0; j < d; j++) if (i != j) for (int k = 0; k < d; k++) for (int l = 0; l < d; l++) if (k != l && (i != k || j != l) && (S[i]-S[j]-S[k]+S[l]) % N == 0) rep++;
        for (int r = rmin; r <= rmax; r++) for (int Dm = 0; Dm < (1 << (d/2)); Dm++) {
          if (r == 0 && Dm == 0) continue;
          int B = d + r, n = 2*N*B;
          EdgeList e; el_init(&e, n);
          for (int gg = 0; gg < N; gg++) for (int i = 0; i < d; i++) {
            int x0 = (0*N + gg)*B, x1;
            int h = (gg + S[i]) % N; x1 = (1*N + h)*B;
            el_add(&e, x0 + i, x1 + i);
            for (int side = 0; side < 2; side++) {
              int xb = (side*N + gg)*B;
              for (int dl = 1; dl <= d/2; dl++) if (Dm >> (dl-1) & 1) el_add(&e, xb+i, xb+(i+dl)%d);
              for (int t = 0; t < r; t++) el_add(&e, xb+i, xb+d+t);
            }
          }
          Graph G = g_build(&e); el_free(&e);
          int *dist = malloc(sizeof(int)*n), *queue = malloc(sizeof(int)*n);
          int64_t Tp = bfs_sum(&G, 0, -1, dist, queue);
          if (Tp < 0) { g_free(&G); free(dist); free(queue); continue; }
          int64_t Th = r ? bfs_sum(&G, d, -1, dist, queue) : 0;
          int64_t W = ((int64_t)2*N*d*Tp + (int64_t)2*N*r*Th)/2;
          int64_t Wp = wiener(&G, 0, dist, queue);
          long long dp = Wp < 0 ? 999999999LL : (long long)(W - Wp);
          printf("N=%d d=%d a=%d c=%d rep=%d r=%d D=%d n=%d W=%lld Tp=%lld dport=%lld\n", N, d, a, c, rep, r, Dm, n, (long long)W, (long long)Tp, dp);
          fflush(stdout);
          g_free(&G); free(dist); free(queue);
        }
      }
    }
  }
  return 0;
}
