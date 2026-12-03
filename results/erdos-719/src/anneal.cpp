// Simulated annealing for counterexamples to Erdos #719 (r=3):
// maximise f(G) = m(G) - 3 nu(G) over 3-graphs G on [n]; counterexample iff f(G) > ex(n) = t(n).
// nu is estimated from below by randomised greedy (so the estimate of f is an upper bound);
// whenever the estimate exceeds t(n) - 1 the exact nu is computed with CaDiCaL.
// Usage: anneal n T seconds seed [start: 0=random,1=turan]
#include "cadical.hpp"
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <random>
#include <vector>
using namespace std;

int n, T, N, NQ;
vector<array<int, 3>> tri;
vector<array<int, 4>> quad, qtri;
int tid[20][20][20];
mt19937_64 rng;

void build() {
  for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) for (int c = b + 1; c < n; c++) { tid[a][b][c] = N++; tri.push_back({a, b, c}); }
  for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) for (int c = b + 1; c < n; c++) for (int d = c + 1; d < n; d++) {
    quad.push_back({a, b, c, d});
    qtri.push_back({tid[a][b][c], tid[a][b][d], tid[a][c][d], tid[b][c][d]});
  }
  NQ = quad.size();
}

vector<int> present(const vector<char> &G) {
  vector<int> p;
  for (int q = 0; q < NQ; q++) if (G[qtri[q][0]] && G[qtri[q][1]] && G[qtri[q][2]] && G[qtri[q][3]]) p.push_back(q);
  return p;
}

int greedy_nu(vector<int> pres, int tries) {
  int best = 0;
  vector<char> used(N);
  for (int t = 0; t < tries; t++) {
    shuffle(pres.begin(), pres.end(), rng);
    fill(used.begin(), used.end(), 0);
    int c = 0;
    for (int q : pres) {
      auto &e = qtri[q];
      if (used[e[0]] || used[e[1]] || used[e[2]] || used[e[3]]) continue;
      used[e[0]] = used[e[1]] = used[e[2]] = used[e[3]] = 1; c++;
    }
    best = max(best, c);
  }
  return best;
}

bool has_packing(const vector<int> &pres, int k) {
  if (k <= 0) return true;
  int m = pres.size();
  if (k > m) return false;
  CaDiCaL::Solver s;
  int v = m;
  vector<vector<int>> by(N);
  for (int i = 0; i < m; i++) for (int t = 0; t < 4; t++) by[qtri[pres[i]][t]].push_back(i + 1);
  for (int e = 0; e < N; e++) for (size_t a = 0; a < by[e].size(); a++) for (size_t b = a + 1; b < by[e].size(); b++) { s.add(-by[e][a]); s.add(-by[e][b]); s.add(0); }
  int TV = ++v; s.add(TV); s.add(0);
  vector<int> prev(k + 1, -TV); prev[0] = TV;
  for (int i = 1; i <= m; i++) {
    vector<int> cur(k + 1, -TV); cur[0] = TV;
    for (int j = 1; j <= min(i, k); j++) {
      int w = ++v; cur[j] = w;
      s.add(-w); s.add(prev[j]); s.add(i); s.add(0);
      s.add(-w); s.add(prev[j]); s.add(prev[j - 1]); s.add(0);
    }
    prev = cur;
  }
  s.add(prev[k]); s.add(0);
  return s.solve() == 10;
}

long long exact_calls = 0;
// returns f estimate; exact when estimate > T-1
int evalf(const vector<char> &G, int m, bool &exact) {
  auto pres = present(G);
  int nu = greedy_nu(pres, 6);
  exact = false;
  if (m - 3 * nu >= T) {
    nu = greedy_nu(pres, 60);
    if (m - 3 * nu >= T) {
      exact_calls++;
      while (has_packing(pres, nu + 1)) nu++;
      exact = true;
    }
  }
  return m - 3 * nu;
}

int main(int argc, char **argv) {
  n = atoi(argv[1]); T = atoi(argv[2]);
  double secs = atof(argv[3]);
  rng.seed(atoll(argv[4]));
  int start = argc > 5 ? atoi(argv[5]) : 0;
  build();
  vector<char> G(N, 0);
  uniform_real_distribution<double> U(0, 1);
  if (start == 1) {  // random Turan-type 3-partition (cyclic)
    vector<int> part(n);
    for (int i = 0; i < n; i++) part[i] = i % 3;
    shuffle(part.begin(), part.end(), rng);
    for (int e = 0; e < N; e++) {
      int a = part[tri[e][0]], b = part[tri[e][1]], c = part[tri[e][2]];
      if (a != b && b != c && a != c) G[e] = 1;
      else if (!(a == b && b == c)) {
        int dbl = (a == b) ? a : (a == c ? a : b);
        int sgl = a ^ b ^ c ^ dbl ^ dbl;  // the remaining class
        if (sgl == (dbl + 1) % 3) G[e] = 1;
      }
    }
  } else {
    for (int e = 0; e < N; e++) G[e] = U(rng) < 0.6;
  }
  int m = accumulate(G.begin(), G.end(), 0);
  bool ex;
  int f = evalf(G, m, ex), bestf = f;
  auto t0 = chrono::steady_clock::now();
  long long it = 0;
  double temp0 = argc > 6 ? atof(argv[6]) : 0.6;
  while (true) {
    double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    if (el > secs) break;
    double temp = temp0 * (1.0 - fmod(el, 600.0) / 600.0) + 0.05;  // restart schedule every 10 min
    int e = rng() % N;
    G[e] ^= 1; int m2 = m + (G[e] ? 1 : -1);
    int f2 = evalf(G, m2, ex);
    if (f2 >= f || U(rng) < exp((f2 - f) / temp)) {
      m = m2; f = f2;
      if (ex && f > T) {
        printf("COUNTEREXAMPLE n=%d m=%d f=%d > T=%d\nEDGES", n, m, f, T);
        for (int i = 0; i < N; i++) if (G[i]) printf(" %d.%d.%d", tri[i][0], tri[i][1], tri[i][2]);
        printf("\n"); fflush(stdout);
        return 2;
      }
      if (f > bestf) bestf = f;
    } else G[e] ^= 1;
    if (++it % 200000 == 0) { fprintf(stderr, "it=%lld t=%.0f m=%d f=%d best=%d exact_calls=%lld\n", it, el, m, f, bestf, exact_calls); }
  }
  printf("done n=%d T=%d iters=%lld best_f_seen=%d (estimates <= T-1 are upper bounds) exact_calls=%lld\n", n, T, it, bestf, exact_calls);
  return 0;
}
