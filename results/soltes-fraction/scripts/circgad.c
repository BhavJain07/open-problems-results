// Gadget search on arc-transitive circulants.
// Base H = Cay(Z_N, S), S = <mu> (multiplicative subgroup of order d containing -1).
// Each x in Z_N becomes d ports (x,i) (arc x -> x + mu^i) + r hubs adjacent to all ports of x.
// Port graph: (x,i) ~ (x,i+delta) for delta in Dset (bitmask over 1..d/2).
// External edges: (x,i) ~ (x+mu^i, i+d/2).
// All ports form one orbit (x->mu x, i->i+1 and translations), all hubs one orbit.
// Output: N d r Dmask mu  n  W  Delta_port Delta_hub
// usage: circgad dmin dmax Nmin Nmax rmax [withhubdelta]
#include "graph.h"

static long long powmod(long long a, long long e, long long m) { long long r = 1 % m; a %= m; while (e) { if (e&1) r = r*a%m; a = a*a%m; e >>= 1; } return r; }
static int gcd(int a, int b) { while (b) { int t = a%b; a = b; b = t; } return a; }

int main(int argc, char **argv) {
  int dmin = atoi(argv[1]), dmax = atoi(argv[2]), Nmin = atoi(argv[3]), Nmax = atoi(argv[4]), rmax = atoi(argv[5]);
  int rmin = argc > 6 ? atoi(argv[6]) : 0;
  for (int N = Nmin; N <= Nmax; N++) {
    for (int d = dmin; d <= dmax; d += 2) {
      // collect distinct subgroups of order d containing -1
      int nsub = 0; static int subs[4096][32];
      for (int mu = 2; mu < N; mu++) {
        if (gcd(mu, N) != 1) continue;
        // order exactly d and mu^(d/2) = -1
        if (powmod(mu, d/2, N) != N-1) continue;
        int ok = 1; for (int k = 1; k < d; k++) if (powmod(mu, k, N) == 1) { ok = 0; break; }
        if (!ok) continue;
        int el[32]; for (int k = 0; k < d; k++) el[k] = (int)powmod(mu, k, N);
        // canonical: sorted
        int sorted[32]; memcpy(sorted, el, sizeof(int)*d);
        for (int a = 0; a < d; a++) for (int b = a+1; b < d; b++) if (sorted[b] < sorted[a]) { int t = sorted[a]; sorted[a] = sorted[b]; sorted[b] = t; }
        int dup = 0;
        for (int q = 0; q < nsub; q++) if (!memcmp(subs[q]+1, sorted, sizeof(int)*d)) { dup = 1; break; }
        if (dup) continue;
        subs[nsub][0] = mu; memcpy(subs[nsub]+1, sorted, sizeof(int)*d); nsub++;
        if (nsub >= 4096) break;
      }
      for (int q = 0; q < nsub; q++) {
        int mu = subs[q][0];
        int pw[32]; for (int k = 0; k < d; k++) pw[k] = (int)powmod(mu, k, N);
        for (int r = rmin; r <= rmax; r++) {
          for (int Dm = 0; Dm < (1 << (d/2)); Dm++) {
            if (r == 0 && Dm == 0) continue;
            int B = d + r, n = N*B;
            EdgeList e; el_init(&e, n);
            for (int x = 0; x < N; x++) {
              for (int i = 0; i < d; i++) {
                int y = (x + pw[i]) % N, j = (i + d/2) % d;
                if (x*B+i < y*B+j) el_add(&e, x*B+i, y*B+j);
                for (int dl = 1; dl <= d/2; dl++) if (Dm >> (dl-1) & 1) el_add(&e, x*B+i, x*B+(i+dl)%d);
                for (int t = 0; t < r; t++) el_add(&e, x*B+i, x*B+d+t);
              }
            }
            Graph g = g_build(&e); el_free(&e);
            int *dist = malloc(sizeof(int)*n), *queue = malloc(sizeof(int)*n);
            int64_t Tp = bfs_sum(&g, 0, -1, dist, queue);
            if (Tp < 0) { g_free(&g); free(dist); free(queue); continue; }
            int64_t Th = r ? bfs_sum(&g, d, -1, dist, queue) : 0;
            int64_t W = ((int64_t)N*d*Tp + (int64_t)N*r*Th)/2;
            int64_t Wp = wiener(&g, 0, dist, queue);
            long long dp = Wp < 0 ? 999999999 : (long long)(W - Wp);
            printf("%d %d %d %d %d %d %lld %lld\n", N, d, r, Dm, mu, n, (long long)W, dp);
            fflush(stdout);
            g_free(&g); free(dist); free(queue);
          }
        }
      }
    }
  }
  return 0;
}
