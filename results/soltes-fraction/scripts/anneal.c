// Simulated annealing over graphs on n vertices maximising the number of Soltes vertices.
// usage: anneal n seconds seed [cap]
// Energy = sum_v min(|Delta_v|, cap) (disconnecting v counts cap) - bonus*zeros.
// Prints every new best and any graph with 5*zeros > 4n (as edge list).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#define MAXN 64
static int n; static uint64_t adj[MAXN];
static unsigned long long rs = 88172645463325252ULL;
static unsigned long long xr(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
// bitset BFS: Wiener of G minus vertex set mask 'del'. returns -1 if disconnected
static long long wiener_mask(uint64_t alive) {
  long long tot = 0; int cnt = __builtin_popcountll(alive);
  for (int s = 0; s < n; s++) {
    if (!(alive >> s & 1)) continue;
    uint64_t seen = 1ULL << s, front = seen; int d = 0; long long sum = 0;
    while (front) {
      uint64_t nf = 0; uint64_t f = front;
      while (f) { int x = __builtin_ctzll(f); f &= f-1; nf |= adj[x]; }
      nf &= alive & ~seen; d++; sum += (long long)d * __builtin_popcountll(nf); seen |= nf; front = nf;
    }
    if (__builtin_popcountll(seen) != cnt) return -1;
    tot += sum;
  }
  return tot/2;
}
static int cap = 40;
static double energy(int *zeros, long long *deltas) {
  uint64_t all = (n == 64) ? ~0ULL : ((1ULL << n) - 1);
  long long W = wiener_mask(all); if (W < 0) { *zeros = 0; return 1e18; }
  double E = 0; int z = 0;
  for (int v = 0; v < n; v++) {
    long long w = wiener_mask(all & ~(1ULL << v));
    long long d = w < 0 ? 1000000 : W - w; deltas[v] = d;
    if (d == 0) z++;
    long long a = d < 0 ? -d : d; E += a < cap ? a : cap;
  }
  *zeros = z; return E - 3.0*cap*z;
}
int main(int argc, char **argv) {
  n = atoi(argv[1]); double secs = atof(argv[2]); rs ^= (unsigned long long)atoll(argv[3]) * 0x9E3779B97F4A7C15ULL; if (argc > 4) cap = atoi(argv[4]);
  time_t t0 = time(NULL); int bestz = 0; long long deltas[MAXN];
  while (difftime(time(NULL), t0) < secs) {
    // random start: cycle + random chords
    memset(adj, 0, sizeof(adj));
    for (int i = 0; i < n; i++) { int j = (i+1)%n; adj[i] |= 1ULL << j; adj[j] |= 1ULL << i; }
    int extra = xr() % (n/2 + 1);
    for (int k = 0; k < extra; k++) { int a = xr()%n, b = xr()%n; if (a != b) { adj[a] |= 1ULL<<b; adj[b] |= 1ULL<<a; } }
    int z; double E = energy(&z, deltas); double T = 20.0;
    for (long it = 0; it < 200000 && difftime(time(NULL), t0) < secs; it++) {
      int a = xr()%n, b = xr()%n; if (a == b) continue;
      adj[a] ^= 1ULL<<b; adj[b] ^= 1ULL<<a;
      int z2; long long dl[MAXN]; double E2 = energy(&z2, dl);
      if (E2 <= E || (double)(xr() % 1000000)/1e6 < __builtin_exp((E - E2)/T)) {
        E = E2; z = z2; memcpy(deltas, dl, sizeof(dl));
        if (z > bestz || 5*z > 4*n) {
          if (z > bestz) bestz = z;
          printf("%s n=%d zeros=%d E=%.0f edges:", 5*z > 4*n ? "HIT" : "best", n, z, E);
          for (int i = 0; i < n; i++) for (int j = i+1; j < n; j++) if (adj[i]>>j&1) printf(" %d-%d", i, j);
          printf("\n"); fflush(stdout);
        }
      } else { adj[a] ^= 1ULL<<b; adj[b] ^= 1ULL<<a; }
      T *= 0.99997; if (T < 0.3) T = 0.3;
    }
  }
  return 0;
}
