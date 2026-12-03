// CEGAR search for counterexamples to the r=3 Erdos--Sauer conjecture (Erdos #719).
//
// Question at fixed n: is there a 3-graph G on [n] with  m(G) - 3 nu(G) >= T+1 ,
// where nu(G) = max number of edge-disjoint K_4^3 in G and T is a target value
// (T = t(n), Turan's construction value).  If not, then (since ex(n) >= t(n))
// max_G (m - 3nu) = t(n) = ex(n) and the conjecture holds at n.
//
// Master (CaDiCaL, incremental): variables x_e (e a triple), y_Q <-> AND_{e in Q} x_e.
// For every packing P of K_n^3 (set of 4-sets pairwise sharing <= 2 points) in the cut
// set C:   sum_e x_e  >=  T + 1 + 3 * #{Q in P : y_Q}.     (valid for any counterexample)
// Plus lex-leader symmetry breaking for all transpositions.
// Oracle: given master model G, find packing of G of size >= k* = ceil((m-T)/3)
//   (greedy, then exact SAT).  If none: G is a genuine counterexample.  Else add cut.
//
// Usage: cegar n T cutfile [seedcuts] [maxiter(0=inf)] [mmin] [designk]
#include "cadical.hpp"
#include <algorithm>
#include <array>
#include <chrono>
#include <climits>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <vector>
using namespace std;

int n, T, N, NQ, MMIN = 0, DESIGNK = 0;
vector<array<int, 3>> tri;
vector<array<int, 4>> quad;
vector<array<int, 4>> qtri;  // triple indices of quad
int tid[16][16][16];
mt19937_64 rng(12345);

static void build() {
  N = 0;
  for (int a = 0; a < n; a++)
    for (int b = a + 1; b < n; b++)
      for (int c = b + 1; c < n; c++) { tid[a][b][c] = N++; tri.push_back({a, b, c}); }
  for (int a = 0; a < n; a++)
    for (int b = a + 1; b < n; b++)
      for (int c = b + 1; c < n; c++)
        for (int d = c + 1; d < n; d++) {
          quad.push_back({a, b, c, d});
          qtri.push_back({tid[a][b][c], tid[a][b][d], tid[a][c][d], tid[b][c][d]});
        }
  NQ = quad.size();
}

// ---------------- master -----------------
CaDiCaL::Solver *S;
int nv = 0;
int newv() { return ++nv; }
vector<int> X, Y;           // x_e, y_Q
vector<vector<int>> C;      // upper counter: C[i][j] -> among first i x's at least j true
void cl(initializer_list<int> l) { for (int v : l) S->add(v); S->add(0); }
void clv(const vector<int> &l) { for (int v : l) S->add(v); S->add(0); }
int TRUEV;

int o(int k) {  // literal meaning "sum x >= k" (only the -> direction is enforced)
  if (k <= 0) return TRUEV;
  if (k > N) return -TRUEV;
  return C[N][k];
}

void build_master() {
  S = new CaDiCaL::Solver;
  TRUEV = newv(); cl({TRUEV});
  X.resize(N); Y.resize(NQ);
  for (int e = 0; e < N; e++) X[e] = newv();
  for (int q = 0; q < NQ; q++) {
    Y[q] = newv();
    for (int k = 0; k < 4; k++) cl({-Y[q], X[qtri[q][k]]});
    cl({Y[q], -X[qtri[q][0]], -X[qtri[q][1]], -X[qtri[q][2]], -X[qtri[q][3]]});
  }
  // upper sequential counter
  C.assign(N + 1, vector<int>(N + 1, 0));
  for (int i = 0; i <= N; i++) C[i][0] = TRUEV;
  for (int j = 1; j <= N; j++) C[0][j] = -TRUEV;
  for (int i = 1; i <= N; i++)
    for (int j = 1; j <= N; j++) {
      if (j > i) { C[i][j] = -TRUEV; continue; }
      int v = newv(); C[i][j] = v;
      // v -> C[i-1][j] or x_i ;  v -> C[i-1][j] or C[i-1][j-1]
      cl({-v, C[i - 1][j], X[i - 1]});
      cl({-v, C[i - 1][j], C[i - 1][j - 1]});
    }
  // base cut: sum x >= T+1
  cl({o(T + 1)});
  if (MMIN > 0) cl({o(MMIN)});  // optional: m >= MMIN (justified externally, e.g. Parker's theorem)
  // symmetry breaking: x <=_lex x o (a b) for all transpositions
  for (int a = 0; a < n; a++)
    for (int b = a + 1; b < n; b++) {
      vector<int> perm(n);
      iota(perm.begin(), perm.end(), 0);
      swap(perm[a], perm[b]);
      int eq = TRUEV;
      for (int e = 0; e < N; e++) {
        array<int, 3> t = {perm[tri[e][0]], perm[tri[e][1]], perm[tri[e][2]]};
        sort(t.begin(), t.end());
        int f = tid[t[0]][t[1]][t[2]];
        if (f == e) continue;
        int xe = X[e], zf = X[f];
        // eq -> (xe <= zf)
        cl({-eq, -xe, zf});
        int ne = newv();
        cl({-eq, xe, zf, ne});
        cl({-eq, -xe, -zf, ne});
        eq = ne;
      }
    }
}

long long ncuts = 0;
void add_cut(const vector<int> &P) {
  // lower sequential counter over y_Q, Q in P: s[j] true if >= j of the first i present
  int p = P.size();
  vector<int> prev(p + 1, -TRUEV); prev[0] = TRUEV;
  for (int i = 1; i <= p; i++) {
    vector<int> cur(p + 1, -TRUEV); cur[0] = TRUEV;
    int y = Y[P[i - 1]];
    for (int j = 1; j <= i; j++) {
      int v = newv(); cur[j] = v;
      if (prev[j] != -TRUEV) cl({-prev[j], v});
      if (j == 1) cl({-y, v});
      else cl({-y, -prev[j - 1], v});
    }
    prev = cur;
  }
  for (int j = 0; j <= p; j++) cl({-prev[j], o(T + 1 + 3 * j)});
  ncuts++;
}

// ---------------- oracle -----------------
vector<int> greedy(const vector<int> &cand, vector<char> &used) {
  vector<int> P;
  for (int q : cand) {
    bool ok = true;
    for (int k = 0; k < 4; k++) if (used[qtri[q][k]]) { ok = false; break; }
    if (ok) { P.push_back(q); for (int k = 0; k < 4; k++) used[qtri[q][k]] = 1; }
  }
  return P;
}

// exact: packing of size >= k among present quads? returns empty + flag
bool sat_packing(const vector<int> &pres, int k, vector<int> &out) {
  CaDiCaL::Solver s;
  int m = pres.size();
  int v = 0;
  vector<int> z(m);
  for (int i = 0; i < m; i++) z[i] = ++v;
  vector<vector<int>> by(N);
  for (int i = 0; i < m; i++) for (int t = 0; t < 4; t++) by[qtri[pres[i]][t]].push_back(i);
  for (int e = 0; e < N; e++)
    for (size_t a = 0; a < by[e].size(); a++)
      for (size_t b = a + 1; b < by[e].size(); b++) { s.add(-z[by[e][a]]); s.add(-z[by[e][b]]); s.add(0); }
  // at least k: lower-direction counter, require s[m][k]
  if (k > m) return false;
  vector<int> prev(k + 1, 0);  // 0 = false constant
  // use explicit constant var
  int TV = ++v; s.add(TV); s.add(0);
  for (int j = 1; j <= k; j++) prev[j] = -TV;
  prev[0] = TV;
  for (int i = 1; i <= m; i++) {
    vector<int> cur(k + 1);
    cur[0] = TV;
    for (int j = 1; j <= k; j++) {
      if (j > i) { cur[j] = -TV; continue; }
      int w = ++v; cur[j] = w;
      // w -> prev[j] or (z_i and prev[j-1])
      s.add(-w); s.add(prev[j]); s.add(z[i - 1]); s.add(0);
      s.add(-w); s.add(prev[j]); s.add(prev[j - 1]); s.add(0);
    }
    prev = cur;
  }
  s.add(prev[k]); s.add(0);
  int r = s.solve();
  if (r != 10) return false;
  out.clear();
  for (int i = 0; i < m; i++) if (s.val(z[i]) > 0) out.push_back(pres[i]);
  return true;
}

int main(int argc, char **argv) {
  if (argc < 4) { fprintf(stderr, "usage: cegar n T cutfile [seedcuts] [maxiter]\n"); return 1; }
  n = atoi(argv[1]); T = atoi(argv[2]);
  string cutfile = argv[3];
  int seeds = argc > 4 ? atoi(argv[4]) : 0;
  long long maxiter = argc > 5 ? atoll(argv[5]) : LLONG_MAX;
  if (maxiter <= 0) maxiter = LLONG_MAX;
  MMIN = argc > 6 ? atoi(argv[6]) : 0;
  DESIGNK = argc > 7 ? atoi(argv[7]) : 0;
  build();
  build_master();
  // load existing cuts (checkpoint)
  {
    ifstream in(cutfile);
    string line;
    while (getline(in, line)) {
      istringstream ss(line);
      string tok; vector<int> P;
      while (ss >> tok) {
        int a, b, c, d;
        if (sscanf(tok.c_str(), "%d.%d.%d.%d", &a, &b, &c, &d) != 4) continue;
        int idx = -1;
        for (int q = 0; q < NQ; q++) if (quad[q] == array<int, 4>{a, b, c, d}) { idx = q; break; }
        P.push_back(idx);
      }
      if (!P.empty()) add_cut(P);
    }
    fprintf(stderr, "loaded %lld cuts\n", ncuts);
  }
  FILE *cf = fopen(cutfile.c_str(), "a");
  auto write_cut = [&](const vector<int> &P) {
    for (int q : P) fprintf(cf, "%d.%d.%d.%d ", quad[q][0], quad[q][1], quad[q][2], quad[q][3]);
    fprintf(cf, "\n"); fflush(cf);
  };
  vector<int> allq(NQ);
  iota(allq.begin(), allq.end(), 0);
  vector<int> design;
  if (DESIGNK > 0) {
    if (!sat_packing(allq, DESIGNK, design)) { fprintf(stderr, "no packing of size %d\n", DESIGNK); return 1; }
    fprintf(stderr, "found packing of K_n of size %zu\n", design.size());
  }
  for (int s = 0; s < seeds; s++) {
    vector<int> P;
    if (DESIGNK > 0) {  // random relabelling of the design
      vector<int> perm(n); iota(perm.begin(), perm.end(), 0); shuffle(perm.begin(), perm.end(), rng);
      for (int q : design) {
        array<int, 4> v = {perm[quad[q][0]], perm[quad[q][1]], perm[quad[q][2]], perm[quad[q][3]]};
        sort(v.begin(), v.end());
        for (int r = 0; r < NQ; r++) if (quad[r] == v) { P.push_back(r); break; }
      }
    } else {
      shuffle(allq.begin(), allq.end(), rng);
      vector<char> used(N, 0);
      P = greedy(allq, used);
    }
    add_cut(P); write_cut(P);
  }
  auto t0 = chrono::steady_clock::now();
  for (long long it = 0; it < maxiter; it++) {
    int r = S->solve();
    double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    if (r == 20) {
      printf("UNSAT after %lld iterations, %lld cuts, %.1fs: no G on %d vertices with m-3nu >= %d\n", it, ncuts, el, n, T + 1);
      return 0;
    }
    vector<char> G(N);
    int m = 0;
    for (int e = 0; e < N; e++) { G[e] = S->val(X[e]) > 0; m += G[e]; }
    vector<int> pres;
    for (int q = 0; q < NQ; q++) {
      bool ok = true;
      for (int k = 0; k < 4; k++) if (!G[qtri[q][k]]) { ok = false; break; }
      if (ok) pres.push_back(q);
    }
    int kstar = (m - T + 2) / 3;
    // greedy tries
    vector<vector<int>> found;
    vector<int> best;
    for (int tr = 0; tr < 300; tr++) {
      shuffle(pres.begin(), pres.end(), rng);
      vector<char> used(N, 0);
      auto P = greedy(pres, used);
      if (P.size() > best.size()) best = P;
      if ((int)P.size() >= kstar && found.size() < 4) found.push_back(P);
    }
    if (found.empty()) {
      vector<int> P;
      if (sat_packing(pres, kstar, P)) found.push_back(P);
      else {
        printf("COUNTEREXAMPLE CANDIDATE n=%d m=%d nu<%d (m-3nu>=%d)\nEDGES", n, m, kstar, m - 3 * (kstar - 1));
        for (int e = 0; e < N; e++) if (G[e]) printf(" %d.%d.%d", tri[e][0], tri[e][1], tri[e][2]);
        printf("\n");
        return 2;
      }
    }
    for (auto &P0 : found) {
      // extend to a maximal packing of K_n
      vector<char> used(N, 0);
      for (int q : P0) for (int k = 0; k < 4; k++) used[qtri[q][k]] = 1;
      shuffle(allq.begin(), allq.end(), rng);
      vector<int> P = P0;
      auto ext = greedy(allq, used);
      P.insert(P.end(), ext.begin(), ext.end());
      add_cut(P); write_cut(P);
    }
    if (it % 100 == 0) {
      fprintf(stderr, "it %lld m=%d k*=%d greedybest=%zu pres=%zu cuts=%lld vars=%d t=%.1fs\n", it, m, kstar, best.size(), pres.size(), ncuts, nv, el);
    }
  }
  printf("maxiter reached\n");
  return 1;
}
